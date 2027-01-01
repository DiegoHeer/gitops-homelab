"""Check, change and create Tandoor recipes over its API.

Every write is previewed first, backed up, and compared with the plan after saving.
The token is read from ~/.config/tandoor/token (set it with `login`). TANDOOR_URL overrides the server.
"""

import argparse
import csv
import difflib
import getpass
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request
import zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

TANDOOR_URL = os.environ.get("TANDOOR_URL", "https://tandoor.local.dynabase.nl").rstrip("/")
TOKEN_FILE = Path.home() / ".config" / "tandoor" / "token"
CACHE_DIR = Path.home() / ".cache" / "tandoor"
USDA_URL = "https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip"

LOGIN_HELP = f"""Make a token in Tandoor: {TANDOOR_URL} > Settings > API, scope "read write".
Then run this in your own terminal and paste the token:
  python3 {Path(__file__).resolve()} login"""

IMPERIAL_UNITS = {"lb", "lbs", "pound", "pounds", "oz", "ounce", "ounces", "fl oz", "inch", "inches"}
NORMAL_UNITS = {
    *("g", "kg", "ml", "l", "tsp", "tbsp", "cup", "pinch", "pcs", "small", "large", "servings"),
    *("bunch", "can", "caps", "cloves", "crowns", "head", "jar", "package", "slices", "sticks", "strips"),
}
NUMBER = r"(?:\d[\d./,]*|[¼½¾⅓⅔⅛])"
IMPERIAL_TEXT = re.compile(
    rf"{NUMBER}[\s-]*(?:(?:lbs?|pounds?|oz|ounces?|inch(?:es)?|fahrenheit)\b|[\"”]|(?:°\s?|degrees?\s+)?F\b|degrees?\s+fahrenheit\b)",
    re.IGNORECASE,
)
AMOUNT_TEXT = re.compile(
    rf"{NUMBER}\s*(?:tsp|tbsp|cups?|teaspoons?|tablespoons?|g|grams?|kg|ml)\b(?:\s+of)?\s+\w+", re.IGNORECASE
)

# Plan name -> Tandoor property type, in the order `usda` prints them.
NUTRITION = {"kcal": "Calories", "protein": "Proteins", "fat": "Fats", "carbs": "Carbohydrates"}
USDA_NUTRIENTS = ("1008", "1003", "1004", "1005")

RECIPE_FIELDS = ("name", "description", "servings", "working_time", "waiting_time", "source_url")
PLAN_KEYS = {"id", "updated_at", "keywords", "steps", "foods", *RECIPE_FIELDS}
STEP_KEYS = {"id", "name", "instruction", "ingredients"}
INGREDIENT_KEYS = {"id", "food", "amount", "unit", "note", "is_header"}
FOOD_KEYS = {"fdc_id", "nutrition", "grams"}


def request(method, path, token, body=None):
    return urllib.request.Request(
        f"{TANDOOR_URL}/api/{path}",
        method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )


def request_status(method, path, token):
    try:
        with urllib.request.urlopen(
            request(method, path, token, None if method == "GET" else {}), timeout=30
        ) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code
    except urllib.error.URLError as error:
        sys.exit(f"Cannot reach {TANDOOR_URL}: {error.reason}")


def call(method, path, body=None):
    token = TOKEN_FILE.read_text().strip() if TOKEN_FILE.exists() else ""
    if not token:
        sys.exit(f"No Tandoor token in {TOKEN_FILE}.\n{LOGIN_HELP}")
    try:
        with urllib.request.urlopen(request(method, path, token, body), timeout=60) as response:
            return json.loads(response.read() or "null")
    except urllib.error.HTTPError as error:
        if error.code in (401, 403):
            sys.exit(f"Tandoor refused the token (HTTP {error.code}): wrong, expired or read-only.\n{LOGIN_HELP}")
        sys.exit(f"{method} {path} failed: HTTP {error.code} {error.read().decode(errors='replace')[:400]}")
    except urllib.error.URLError as error:
        sys.exit(f"Cannot reach {TANDOOR_URL}: {error.reason}")


def fetch_all(kind):
    rows, page = [], 1
    while True:
        answer = call("GET", f"{kind}/?page_size=200&page={page}")
        rows += answer["results"]
        if not answer.get("next"):
            return rows
        page += 1


def fetch_recipes(ids=None):
    ids = ids or [row["id"] for row in fetch_all("recipe")]
    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(lambda id: call("GET", f"recipe/{id}/"), ids))


def save_backup(recipes, foods, conversions, label):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = CACHE_DIR / f"{label}-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}.json"
    path.write_text(json.dumps({"recipes": recipes, "foods": foods, "conversions": conversions}))
    print(f"backup: {path}")
    return path


def to_plan(recipe):
    """The editable part of a recipe, as `apply` reads it."""
    return {
        "id": recipe["id"],
        "updated_at": recipe["updated_at"],
        **{field: recipe.get(field) for field in RECIPE_FIELDS},
        "keywords": [keyword["name"] for keyword in recipe.get("keywords") or []],
        "steps": [
            {
                "id": step["id"],
                "name": step.get("name") or "",
                "instruction": step["instruction"],
                "ingredients": [
                    {
                        "id": row["id"],
                        "food": row["food"] and row["food"]["name"],
                        "amount": row["amount"],
                        "unit": row["unit"] and row["unit"]["name"],
                        "note": row["note"] or "",
                        **({"is_header": True} if row["is_header"] else {}),
                    }
                    for row in step["ingredients"]
                ],
            }
            for step in recipe["steps"]
        ],
    }


def ingredient_line(row):
    # Tandoor keeps 4 decimals, so 1/3 comes back as 0.3333.
    if row.get("is_header"):
        return f"  [{row.get('note')}]"
    words = [f"{round(row['amount'], 3):g}" if row.get("amount") else "", row.get("unit") or "", row["food"] or ""]
    note = (row.get("note") or "").strip()
    return "  " + " ".join(word for word in words if word) + (f" ({note})" if note else "")


def render(plan):
    """One text line per fact, so two recipes can be compared with a plain diff."""
    lines = [f"{field}: {str(plan.get(field) or '').strip()}" for field in RECIPE_FIELDS]
    lines.append("keywords: " + ", ".join(sorted(plan.get("keywords") or [])))
    for number, step in enumerate(plan["steps"], 1):
        title = f"[{step['name']}] " if step.get("name") else ""
        lines += f"Step {number}: {title}{step['instruction'].strip()}".splitlines()
        lines += [ingredient_line(row) for row in step.get("ingredients") or []]
    return lines


def diff(old, new):
    return list(difflib.unified_diff(old, new, "before", "after", lineterm="", n=1))[2:]


def singular(name):
    return {
        re.sub(r"(?<=\w\w)ies$", "y", re.sub(r"oes$", "o", word)).removesuffix("s")
        for word in re.findall(r"[^\W\d_]+", name.lower())
    }


def wrong_step_problems(steps):
    """Ingredients that their own step does not name, while another step names them but does not list them."""
    listed = [{row["food"]["name"] for row in step["ingredients"] if row["food"]} for step in steps]
    for number, step in enumerate(steps, 1):
        for row in step["ingredients"]:
            words = singular(row["food"]["name"]) if row["food"] else set()
            if not words or words & singular(step["instruction"]):
                continue
            other = next(
                (
                    n
                    for n, s in enumerate(steps, 1)
                    if words <= singular(s["instruction"]) and row["food"]["name"] not in listed[n - 1]
                ),
                None,
            )
            if other:
                yield f"{row['food']['name']} is on step {number}, but step {other} names it"


def ingredient_problems(row):
    unit = row["unit"] and row["unit"]["name"]
    if row["is_header"] or not row["amount"]:
        return
    line = ingredient_line({**row, "food": row["food"] and row["food"]["name"], "unit": unit}).strip()
    if not unit:
        yield f"no unit (use pcs): {line}"
    elif unit in IMPERIAL_UNITS:
        yield f"imperial unit: {line}"
    elif unit not in NORMAL_UNITS:
        yield f"odd unit: {line}"


def nutrition_problems(recipe):
    found = set()
    for nutrient in (recipe.get("food_properties") or {}).values():
        for value in nutrient["food_values"].values():
            food = value["food"]["name"]
            if value.get("missing_conversion"):
                found.add(f"{food}: no grams for {value['missing_conversion']['base_unit']['name']}")
            elif value["value"] is None and not value.get("missing_unit"):
                found.add(f"{food}: no nutrition")
    return sorted(found)


def find_problems(recipe):
    problems = []
    if not recipe["source_url"]:
        problems.append("no source link")
    if not recipe["working_time"]:
        problems.append("no working time")
    for number, step in enumerate(recipe["steps"], 1):
        text = step["instruction"]
        problems += [f"step {number}: {problem}" for row in step["ingredients"] for problem in ingredient_problems(row)]
        problems += [f"step {number}: imperial in text: {match[0]}" for match in IMPERIAL_TEXT.finditer(text)]
        problems += [
            f"step {number}: amount in text does not scale: {match[0]}" for match in AMOUNT_TEXT.finditer(text)
        ]
        if re.fullmatch(r"\W*enjoy\W*", text, re.IGNORECASE):
            problems.append(f"step {number}: only says 'Enjoy'")
    return problems + list(wrong_step_problems(recipe["steps"])) + nutrition_problems(recipe)


def duplicate_food_problems(recipes):
    """Different foods in use whose names differ only in case, plural or word order."""
    names = defaultdict(set)
    for recipe in recipes:
        for step in recipe["steps"]:
            for row in step["ingredients"]:
                if row["food"]:
                    names[frozenset(singular(row["food"]["name"]))].add(row["food"]["name"])
    return [f"same food, different names: {', '.join(sorted(group))}" for group in names.values() if len(group) > 1]


class Catalog:
    """Foods, units and gram weights that exist in Tandoor, found by name."""

    def __init__(self):
        self.foods = {food["name"]: food for food in fetch_all("food")}
        self.units = {unit["name"]: unit for unit in fetch_all("unit")}
        self.conversions = fetch_all("unit-conversion")

    def find(self, name):
        matches = [name] if name in self.foods else [known for known in self.foods if known.lower() == name.lower()]
        if len(matches) > 1:
            sys.exit(f"food '{name}' can be: {', '.join(matches)}. Use the exact name.")
        return self.foods[matches[0]] if matches else None

    def food(self, name):
        """Id and name only: Tandoor writes every food field it receives back to that food."""
        food = self.find(name)
        return {"id": food["id"], "name": food["name"]} if food else {"name": name}

    def nutrition(self, name):
        food = self.find(name) or {}
        basis = (food.get("properties_food_amount"), (food.get("properties_food_unit") or {}).get("name"))
        if basis != (100, "g"):
            return {}
        stored = {row["property_type"]["name"]: row["property_amount"] for row in food["properties"]}
        return {key: stored[kind] for key, kind in NUTRITION.items() if stored.get(kind) is not None}

    def gram_rows(self, name):
        """Unit -> (conversion, grams per unit). Tandoor accepts both '1 cup = 90 g' and '90 g = 1 cup'."""
        rows = {}
        for row in self.conversions:
            if row["food"] and row["food"]["name"] == name:
                base, converted = row["base_unit"]["name"], row["converted_unit"]["name"]
                if converted == "g":
                    rows[base] = (row, row["converted_amount"] / row["base_amount"])
                elif base == "g":
                    rows[converted] = (row, row["base_amount"] / row["converted_amount"])
        return rows

    def grams(self, name):
        return {unit: grams for unit, (_, grams) in self.gram_rows(name).items()}

    def unit(self, name):
        if name and name not in self.units:
            sys.exit(f"unknown unit '{name}'. Known: {', '.join(sorted(self.units))}")
        return self.units[name] if name else None

    def similar(self, name):
        def overlap(other):
            return len(singular(name) & singular(other)) / len(singular(name) | singular(other) or {""})

        sharing = [food["name"] for food in self.foods.values() if overlap(food["name"])]
        close = difflib.get_close_matches(name, self.foods, 3)
        return sorted({*sharing, *close}, key=overlap, reverse=True)[:6]


def reject_unknown(given, allowed, where):
    unknown = set(given) - allowed
    if unknown:
        sys.exit(f"unknown key in {where}: {', '.join(sorted(unknown))}. Allowed: {', '.join(sorted(allowed))}")


def read_plan(path):
    plan = json.loads(Path(path).read_text())
    reject_unknown(plan, PLAN_KEYS, "plan")
    if "steps" not in plan and set(plan) != {"foods"}:
        sys.exit("a plan needs `steps`, or only `foods`")
    steps = plan.get("steps") or []
    rows = [row for step in steps for row in step.get("ingredients") or []]
    for items, allowed, what in ((steps, STEP_KEYS, "step"), (rows, INGREDIENT_KEYS, "ingredient")):
        for item in items:
            reject_unknown(item, allowed, what)
        ids = [item["id"] for item in items if item.get("id") is not None]
        if len(ids) != len(set(ids)):
            sys.exit(f"a {what} id is used twice. Leave out `id` on the copy.")
    for name, details in (plan.get("foods") or {}).items():
        reject_unknown(details, FOOD_KEYS, f"food {name}")
        nutrition = details.get("nutrition")
        if nutrition and set(nutrition) != set(NUTRITION):
            sys.exit(f"nutrition of {name} needs exactly: {', '.join(NUTRITION)}")
    return plan


def read_current(plan):
    """The recipe that the plan changes, or None when the plan makes a new one."""
    if "id" in plan:
        recipe = call("GET", f"recipe/{plan['id']}/")
        if recipe["updated_at"] != plan.get("updated_at"):
            sys.exit(f"recipe {plan['id']} changed in Tandoor after this draft. Make a new draft.")
        return recipe
    same_name = [r for r in fetch_all("recipe") if r["name"].lower() == plan["name"].lower()]
    if same_name:
        sys.exit(f"recipe '{plan['name']}' already exists (id {same_name[0]['id']}). Use `draft` to change it.")
    return None


def fill_missing(plan, current):
    """A field that the plan leaves out keeps its value; a new recipe must name its servings."""
    old = to_plan(current) if current else {"description": "", "working_time": 0, "waiting_time": 0, "source_url": ""}
    for field in (*RECIPE_FIELDS, "keywords"):
        if plan.get(field) is None:
            plan[field] = old.get(field)
    if not plan["servings"]:
        sys.exit("a new recipe needs `servings`")


def by_id(rows, id, what):
    """The existing row to build on, so fields that the plan does not hold (time, file) stay."""
    if id is None:
        return {}
    if id not in rows:
        sys.exit(f"{what} id {id} is not in this recipe. Leave out `id` for a new {what}.")
    return rows[id]


def recipe_body(plan, current, catalog):
    old_steps = {step["id"]: step for step in (current or {"steps": []})["steps"]}
    old_rows = {row["id"]: row for step in old_steps.values() for row in step["ingredients"]}

    def ingredient(order, row):
        food = row.get("food")
        return {
            "no_amount": False,
            **by_id(old_rows, row.get("id"), "ingredient"),
            "food": catalog.food(food) if food else None,
            "unit": catalog.unit(row.get("unit")),
            "amount": row.get("amount") or 0,
            "note": row.get("note") or "",
            "is_header": bool(row.get("is_header")),
            "order": order,
        }

    def step(order, planned):
        return {
            **by_id(old_steps, planned.get("id"), "step"),
            "name": planned.get("name") or "",
            "instruction": planned["instruction"],
            "order": order,
            "ingredients": [ingredient(n, row) for n, row in enumerate(planned.get("ingredients") or [])],
        }

    return {
        **{field: plan[field] for field in RECIPE_FIELDS if plan.get(field) is not None},
        "keywords": [{"name": name} for name in plan.get("keywords") or []],
        "steps": [step(n, planned) for n, planned in enumerate(plan["steps"])],
    }


def with_stored_names(plan, catalog):
    """Write food names as Tandoor has them, so 'cumin' and 'Cumin' compare as equal."""
    plan["foods"] = {catalog.food(name)["name"]: details for name, details in (plan.get("foods") or {}).items()}
    for row in (row for step in plan.get("steps") or [] for row in step.get("ingredients") or []):
        if row.get("food"):
            row["food"] = catalog.food(row["food"])["name"]
    return plan


def planned_nutrition(details):
    if details.get("nutrition"):
        return details["nutrition"]
    if not details.get("fdc_id"):
        return None
    match = next((food for food in usda_foods() if food["id"] == str(details["fdc_id"])), None)
    if not match:
        sys.exit(f"USDA food {details['fdc_id']} is not in the list. Find one with `usda <text>`.")
    return dict(zip(NUTRITION, match["nutrition"]))


def nutrition_text(nutrition):
    return ", ".join(f"{key} {value:g}" for key, value in nutrition.items()) or "no nutrition"


def grams_text(grams):
    return "; ".join(f"1 {unit} = {amount:g} g" for unit, amount in grams.items()) or "no gram weights"


def food_lines(plan, catalog):
    """New foods, changed nutrition, and what is still missing to count calories."""
    units = defaultdict(set)
    for row in (row for step in plan.get("steps") or [] for row in step.get("ingredients") or []):
        if row.get("food"):
            units[row["food"]] |= {row.get("unit")} if row.get("amount") else set()
    for name in dict.fromkeys([*plan["foods"], *units]):
        details = plan["foods"].get(name, {})
        if not catalog.find(name):
            yield f"NEW FOOD {name} (similar: {', '.join(catalog.similar(name)) or 'none'})"
        old, new = catalog.nutrition(name), planned_nutrition(details)
        if new:
            yield f"{name}, per 100 g: {nutrition_text(old)} -> {nutrition_text(new)}"
        elif len(old) < len(NUTRITION) and (units[name] or not catalog.find(name)):
            yield f"WARNING {name}: nutrition is not complete ({nutrition_text(old)})"
        old_grams, new_grams = catalog.grams(name), details.get("grams") or {}
        for unit, grams in new_grams.items():
            catalog.unit(unit)
            yield f"{name}: 1 {unit} = {grams} g" + (f" (was {old_grams[unit]:g} g)" if unit in old_grams else "")
        for unit in sorted(units[name] - {None, "g", "kg", *old_grams, *new_grams}):
            yield f"WARNING {name}: no gram weight for {unit}"


def save_nutrition(food, details, catalog, property_types):
    nutrition = planned_nutrition(details)
    if not nutrition:
        return
    old = {row["property_type"]["name"]: row for row in food.get("properties") or []}
    changed = {
        NUTRITION[key]: {
            **old.get(NUTRITION[key], {}),
            "property_type": property_types[NUTRITION[key]],
            "property_amount": amount,
        }
        for key, amount in nutrition.items()
    }
    body = {
        "properties": [*{**old, **changed}.values()],
        "properties_food_amount": 100,
        "properties_food_unit": catalog.unit("g"),
    }
    if details.get("fdc_id"):
        body["fdc_id"] = details["fdc_id"]
    saved = call("PATCH", f"food/{food['id']}/", body)
    amounts = {row["property_type"]["name"]: float(row["property_amount"] or 0) for row in saved["properties"]}
    if any(amounts.get(NUTRITION[key]) != float(amount or 0) for key, amount in nutrition.items()):
        sys.exit(f"VERIFY FAILED: nutrition of {food['name']} is {amounts}")


def save_grams(food, grams, catalog):
    rows = catalog.gram_rows(food["name"])
    for unit, amount in grams.items():
        body = {
            "base_amount": 1,
            "base_unit": catalog.unit(unit),
            "converted_amount": amount,
            "converted_unit": catalog.unit("g"),
            "food": {"id": food["id"], "name": food["name"]},
        }
        if unit in rows:
            saved = call("PATCH", f"unit-conversion/{rows[unit][0]['id']}/", body)
        else:
            saved = call("POST", "unit-conversion/", body)
        if float(saved["converted_amount"]) != float(amount):
            sys.exit(f"VERIFY FAILED: 1 {unit} {food['name']} is {saved['converted_amount']} g, not {amount}")


def save_foods(planned, catalog):
    property_types = {row["name"]: row for row in fetch_all("property-type")} if planned else {}
    for name, details in planned.items():
        food = catalog.find(name) or call("POST", "food/", {"name": name})
        catalog.foods[food["name"]] = food
        save_nutrition(food, details, catalog, property_types)
        save_grams(food, details.get("grams") or {}, catalog)


def save_recipe(body, id, wanted):
    """Save, read back, and stop when the stored recipe is not the wanted one."""
    saved = call("PATCH", f"recipe/{id}/", body) if id else call("POST", "recipe/", {**body, "internal": True})
    stored = call("GET", f"recipe/{saved['id']}/")
    differences = diff(render(wanted), render(to_plan(stored)))
    if differences:
        sys.exit("\n".join([f"VERIFY FAILED: recipe {saved['id']} is not as planned:", *differences]))
    return stored


def command_login(_):
    token = getpass.getpass("Paste the Tandoor token (it stays hidden): ").strip()
    if not token or request_status("GET", "recipe/?page_size=1", token) != 200:
        sys.exit("Tandoor rejected this token. Nothing saved.")
    # Recipe 0 never exists: 404 proves that the token may write, without changing anything.
    if request_status("PATCH", "recipe/0/", token) != 404:
        sys.exit('This token is read-only. Nothing saved. Make one with scope "read write".')
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    TOKEN_FILE.touch(mode=0o600)
    TOKEN_FILE.chmod(0o600)
    TOKEN_FILE.write_text(token + "\n")
    print(f"Token works. Saved in {TOKEN_FILE}")


def command_check(arguments):
    recipes = fetch_recipes(arguments.ids)
    found = {f"{recipe['id']} {recipe['name']}": find_problems(recipe) for recipe in recipes}
    if not arguments.ids:
        found["all recipes"] = duplicate_food_problems(recipes)
    for title, problems in found.items():
        if problems:
            print("\n  - ".join([title, *problems]))
    print(f"{len(recipes)} checked, {sum(map(bool, found.values()))} with something to look at")


def command_list(_):
    for recipe in sorted(fetch_all("recipe"), key=lambda row: row["name"]):
        print(recipe["id"], recipe["name"])


def command_foods(arguments):
    catalog = Catalog()
    found = [
        catalog.foods[name] for name in sorted(catalog.foods, key=str.lower) if arguments.text.lower() in name.lower()
    ]
    for food in found:
        if not arguments.text:
            print(food["name"])
            continue
        uses = call("GET", f"recipe/?foods={food['id']}&page_size=1")["count"]
        print(f"{food['name']} (in {uses} recipes)")
        print(f"    {nutrition_text(catalog.nutrition(food['name']))} | {grams_text(catalog.grams(food['name']))}")
    if not found:
        print("none")


def command_show(arguments):
    recipe = call("GET", f"recipe/{arguments.id}/")
    print("\n".join(render(to_plan(recipe))))
    for nutrient in (recipe.get("food_properties") or {}).values():
        print(
            f"{nutrient['name']} per portion: {nutrient['total_value'] / recipe['servings']:.0f} {nutrient['unit'] or ''}"
        )


def command_draft(arguments):
    print(json.dumps(to_plan(call("GET", f"recipe/{arguments.id}/")), indent=2, ensure_ascii=False))


def command_backup(_):
    save_backup(fetch_recipes(), fetch_all("food"), fetch_all("unit-conversion"), "all")


def use_current_names(recipe):
    """Tandoor renames nested objects to the name it receives, so a restore must not send old names."""
    rows = [row for step in recipe["steps"] for row in step["ingredients"]]
    for key in ("food", "unit"):
        names = {item["id"]: item["name"] for item in fetch_all(key)}
        for row in rows:
            if row[key]:
                id, name = row[key]["id"], row[key]["name"]
                row[key] = {"id": id, "name": names[id]} if id in names else {"name": name}
    names = {item["id"]: item["name"] for item in fetch_all("keyword")} if recipe["keywords"] else {}
    recipe["keywords"] = [{"name": names.get(item["id"], item["name"])} for item in recipe["keywords"]]


def command_restore(arguments):
    backup = json.loads(Path(arguments.file).read_text())
    old = next((recipe for recipe in backup["recipes"] if recipe["id"] == arguments.id), None)
    if not old:
        sys.exit(f"recipe {arguments.id} is not in this backup")
    save_backup([call("GET", f"recipe/{arguments.id}/")], [], [], "before-restore")
    use_current_names(old)
    body = {key: old[key] for key in (*RECIPE_FIELDS, "keywords", "steps")}
    save_recipe(body, arguments.id, to_plan(old))
    print(f"recipe {arguments.id} restored and verified. Food nutrition and gram weights are not restored.")


def command_apply(arguments):
    plan = read_plan(arguments.plan)
    catalog = Catalog()
    has_recipe = "steps" in plan
    current = read_current(plan) if has_recipe else None
    if has_recipe:
        fill_missing(plan, current)
    with_stored_names(plan, catalog)
    print("\n".join(food_lines(plan, catalog)))
    if has_recipe:
        body = recipe_body(plan, current, catalog)
        print("\n".join(diff(render(to_plan(current)), render(plan)) if current else render(plan)))
    if not arguments.go:
        print("\nPREVIEW ONLY, nothing saved. Add --go after Diego approves.")
        return

    touched = [catalog.find(name) for name in plan["foods"] if catalog.find(name)]
    save_backup([current] if current else [], touched, catalog.conversions, f"recipe-{plan.get('id', 'new')}")
    save_foods(plan["foods"], catalog)
    if not has_recipe:
        print("foods saved and verified")
        return
    body = recipe_body(plan, current, catalog)
    stored = save_recipe(body, plan.get("id"), plan)
    print(f"saved and verified: {TANDOOR_URL}/recipe/{stored['id']}")
    print(
        "\n  - ".join(["still to look at:", *find_problems(stored)]) if find_problems(stored) else "no problems found"
    )


def usda_foods():
    """USDA SR Legacy foods with nutrition per 100 g and household weights; downloaded once."""
    cached = CACHE_DIR / "usda.json"
    if cached.exists():
        return json.loads(cached.read_text())
    try:
        with urllib.request.urlopen(USDA_URL, timeout=120) as response:
            archive = zipfile.ZipFile(io.BytesIO(response.read()))
    except urllib.error.URLError as error:
        sys.exit(f"Cannot download the USDA list: {error.reason}")

    def rows(filename):
        member = next(name for name in archive.namelist() if name.endswith(f"/{filename}") or name == filename)
        return csv.DictReader(io.TextIOWrapper(archive.open(member), encoding="utf-8"))

    nutrients, weights = defaultdict(dict), defaultdict(list)
    for row in rows("food_nutrient.csv"):
        if row["nutrient_id"] in USDA_NUTRIENTS:
            nutrients[row["fdc_id"]][row["nutrient_id"]] = float(row["amount"])
    for row in rows("food_portion.csv"):
        weights[row["fdc_id"]].append(
            f"{row['amount']} {row['modifier'] or row['portion_description']} = {row['gram_weight']} g"
        )
    foods = [
        {
            "id": row["fdc_id"],
            "name": row["description"],
            "nutrition": [nutrients[row["fdc_id"]].get(nutrient, 0) for nutrient in USDA_NUTRIENTS],
            "weights": weights[row["fdc_id"]],
        }
        for row in rows("food.csv")
    ]
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    partial = cached.with_suffix(".partial")
    partial.write_text(json.dumps(foods))
    partial.replace(cached)
    return foods


def command_usda(arguments):
    words = arguments.text.lower().split()
    matches = [food for food in usda_foods() if all(word in food["name"].lower() for word in words)]
    for food in sorted(matches, key=lambda food: len(food["name"]))[:25]:
        nutrition = ", ".join(f"{key} {value:g}" for key, value in zip(NUTRITION, food["nutrition"]))
        print(f"{food['id']} {food['name']}\n    {nutrition} | {'; '.join(food['weights'])}")
    print(f"{len(matches)} found" + (", first 25 shown" if len(matches) > 25 else ""))


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(required=True)

    def command(name, run, help):
        added = commands.add_parser(name, help=help)
        added.set_defaults(run=run)
        return added

    command("login", command_login, "ask for the API token, test it and save it")
    command("list", command_list, "recipe ids and names")
    command("foods", command_foods, "existing food names; with text also use, nutrition and gram weights").add_argument(
        "text", nargs="?", default=""
    )
    command("show", command_show, "one recipe as text").add_argument("id", type=int)
    command("check", command_check, "find problems (all recipes without ids)").add_argument("ids", type=int, nargs="*")
    command("draft", command_draft, "one recipe as an editable plan").add_argument("id", type=int)
    apply = command("apply", command_apply, "preview a plan; with --go back up, save and verify")
    apply.add_argument("plan")
    apply.add_argument("--go", action="store_true", help="save for real")
    command("usda", command_usda, "nutrition and gram weights of a food").add_argument("text")
    command("backup", command_backup, "save all recipes, foods and conversions")
    restore = command("restore", command_restore, "put one recipe back from a backup")
    restore.add_argument("file")
    restore.add_argument("id", type=int)

    parsed = parser.parse_args(arguments)
    parsed.run(parsed)


if __name__ == "__main__":
    main()
