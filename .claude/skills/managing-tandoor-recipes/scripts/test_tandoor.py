"""Run with: python3 -m unittest discover -s .claude/skills/managing-tandoor-recipes/scripts"""

import contextlib
import copy
import io
import json
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import tandoor

GRAM = {"id": 3, "name": "g"}
TSP = {"id": 12, "name": "tsp"}
POUND = {"id": 6, "name": "lb"}
CUMIN = {"id": 1, "name": "Cumin", "properties": []}
PER_100_G = {"properties_food_amount": 100.0, "properties_food_unit": GRAM}
TURKEY = {"id": 2, "name": "ground turkey", "properties": []}


def ingredient(id, food, amount, unit, note=""):
    return {
        "id": id,
        "food": food,
        "amount": amount,
        "unit": unit,
        "note": note,
        "order": 0,
        "is_header": False,
        "no_amount": False,
    }


def recipe(**changes):
    base = {
        "id": 9,
        "name": "Chili",
        "description": "",
        "servings": 4,
        "working_time": 20,
        "waiting_time": 0,
        "source_url": "https://example.com/chili",
        "keywords": [],
        "updated_at": "2027-01-01T10:00:00",
        "food_properties": {},
        "steps": [
            {
                "id": 90,
                "name": "",
                "instruction": "Cook the turkey with cumin.",
                "order": 0,
                "time": 7,
                "ingredients": [ingredient(900, TURKEY, 450.0, GRAM), ingredient(901, CUMIN, 1.0, TSP, "ground")],
            },
            {"id": 91, "name": "", "instruction": "Serve.", "order": 1, "time": 0, "ingredients": []},
        ],
    }
    return {**copy.deepcopy(base), **changes}


def one_step(instruction, *ingredients):
    return recipe(steps=[{"id": 1, "name": "", "instruction": instruction, "order": 0, "ingredients": [*ingredients]}])


class FakeTandoor:
    """Keeps recipes, foods and conversions in memory and records every write."""

    def __init__(self, *recipes, corrupt=None):
        self.recipes = {r["id"]: r for r in recipes}
        self.foods = [copy.deepcopy(CUMIN), copy.deepcopy(TURKEY)]
        self.conversions = []
        self.writes = []
        self.corrupt = corrupt

    def __call__(self, method, path, body=None):
        if method != "GET":
            self.writes.append((method, path))
        kind, _, rest = path.partition("/")
        key = rest.strip("/")
        if method == "GET" and (not key or key.startswith("?")):
            rows = {
                "recipe": list(self.recipes.values()),
                "food": self.foods,
                "unit": [GRAM, TSP, POUND],
                "unit-conversion": self.conversions,
                "keyword": [{"id": 5, "name": "dinner"}],
                "property-type": [
                    {"id": 4, "name": "Calories"},
                    {"id": 1, "name": "Proteins"},
                    {"id": 2, "name": "Fats"},
                    {"id": 3, "name": "Carbohydrates"},
                ],
            }[kind]
            return {"results": copy.deepcopy(rows), "next": None, "count": len(rows)}
        if kind == "food":
            food = (
                {"id": 50, "properties": []} if method == "POST" else next(f for f in self.foods if f["id"] == int(key))
            )
            food.update(body or {})
            if method == "POST":
                self.foods.append(food)
            return copy.deepcopy(food)
        if kind == "unit-conversion":
            self.conversions.append({"id": 70, **body})
            return self.conversions[-1]
        if method == "POST":
            key = 77
            self.recipes[key] = {"id": key, "food_properties": {}, "updated_at": "now"}
        stored = self.recipes[int(key)]
        if body:
            stored.update(copy.deepcopy(body))
            for row in [*stored["steps"], *(i for s in stored["steps"] for i in s["ingredients"])]:
                row.setdefault("id", 1000)
            if self.corrupt:
                self.corrupt(stored)
        return copy.deepcopy(stored)


class WithFakeTandoor(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.patch("CACHE_DIR", self.folder / "cache")
        self.patch("TOKEN_FILE", self.folder / "config" / "token")

    def patch(self, name, value):
        patcher = mock.patch.object(tandoor, name, value)
        patcher.start()
        self.addCleanup(patcher.stop)

    def use(self, *recipes, **options):
        fake = FakeTandoor(*recipes, **options)
        self.patch("call", fake)
        return fake

    def run_command(self, *arguments):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            tandoor.main([str(argument) for argument in arguments])
        return output.getvalue()

    def fails(self, *arguments):
        with self.assertRaises(SystemExit) as stopped:
            self.run_command(*arguments)
        return str(stopped.exception.code)

    def plan_file(self, plan):
        path = self.folder / "plan.json"
        path.write_text(json.dumps(plan))
        return path


class ProblemTests(unittest.TestCase):
    def assertProblem(self, text, checked):
        self.assertIn(text, "\n".join(tandoor.find_problems(checked)))

    def test_clean_recipe_has_no_problems(self):
        self.assertEqual(tandoor.find_problems(recipe()), [])

    def test_imperial_units(self):
        self.assertProblem("imperial unit", one_step("Cook turkey.", ingredient(1, TURKEY, 1, POUND)))
        for text in (
            "Cut in 1/2 inch pieces.",
            "Bake at 400°F.",
            "Heat to 165F.",
            "Use a 9-inch pan.",
            "Heat to 400 degrees F.",
            "Heat to 400 degrees Fahrenheit.",
            'Cut 1" cubes.',
            "Add 8 oz.",
        ):
            with self.subTest(text):
                self.assertProblem("imperial", one_step(text))

    def test_metric_and_spoons_are_fine(self):
        self.assertEqual(tandoor.find_problems(one_step("Bake at 200°C in a 20 cm pan. Use 5 forks.")), [])

    def test_counted_item_without_unit(self):
        self.assertProblem("no unit", one_step("Cook turkey.", ingredient(1, TURKEY, 2, None)))

    def test_odd_unit(self):
        self.assertProblem("odd unit", one_step("Cook turkey.", ingredient(1, TURKEY, 2, {"id": 48, "name": "bay"})))

    def test_amount_in_step_text(self):
        for text in ("Add 1 tsp cumin.", "Add 1/2 tablespoon of cumin.", "Add ½ cup water.", "Add 200 g flour."):
            with self.subTest(text):
                self.assertProblem("does not scale", one_step(text))

    def test_ingredient_used_in_another_step(self):
        checked = recipe()
        checked["steps"][0]["instruction"] = "Cook the turkey."
        checked["steps"][1]["instruction"] = "Sprinkle with cumin."
        self.assertProblem("Cumin is on step 1, but step 2 names it", checked)
        checked["steps"][1]["ingredients"] = [ingredient(902, CUMIN, 1, TSP)]
        self.assertEqual(tandoor.find_problems(checked), [])

    def test_plurals(self):
        self.assertEqual(tandoor.singular("Tomatoes berries eggs"), {"tomato", "berry", "egg"})

    def test_missing_link_time_and_enjoy(self):
        checked = recipe(source_url="", working_time=0)
        checked["steps"][1]["instruction"] = "Enjoy!"
        for text in ("no source link", "no working time", "Enjoy"):
            self.assertProblem(text, checked)

    def test_missing_nutrition(self):
        value = {"food": {"name": "Cumin"}, "value": None}
        self.assertProblem("Cumin: no nutrition", recipe(food_properties={"4": {"food_values": {"1": value}}}))
        value = {**value, "missing_conversion": {"base_unit": {"name": "tsp"}, "converted_unit": {"name": "g"}}}
        self.assertProblem("Cumin: no grams for tsp", recipe(food_properties={"4": {"food_values": {"1": value}}}))


class ApplyTests(WithFakeTandoor):
    def draft(self):
        return json.loads(self.run_command("draft", 9))

    def test_preview_writes_nothing_and_shows_the_change(self):
        fake = self.use(recipe())
        plan = self.draft()
        plan["steps"][0]["ingredients"][1]["amount"] = 2
        output = self.run_command("apply", self.plan_file(plan))
        self.assertIn("-  1 tsp Cumin (ground)", output)
        self.assertIn("+  2 tsp Cumin (ground)", output)
        self.assertEqual(fake.writes, [])

    def test_preview_shows_a_dropped_ingredient_and_step(self):
        self.use(recipe())
        plan = self.draft()
        del plan["steps"][1]
        del plan["steps"][0]["ingredients"][0]
        output = self.run_command("apply", self.plan_file(plan))
        self.assertIn("-  450 g ground turkey", output)
        self.assertIn("-Step 2: Serve.", output)

    def test_change_keeps_ids_and_hidden_fields(self):
        fake = self.use(recipe())
        plan = self.draft()
        plan["steps"][1]["ingredients"].append({"food": "cumin", "amount": 0.5, "unit": "tsp"})
        self.assertIn("saved and verified", self.run_command("apply", self.plan_file(plan), "--go"))
        first, second = fake.recipes[9]["steps"]
        self.assertEqual((first["id"], first["time"], [i["id"] for i in first["ingredients"]]), (90, 7, [900, 901]))
        self.assertEqual(second["ingredients"][0]["food"]["id"], 1)

    def test_rounding_by_tandoor_is_not_a_difference(self):
        def round_amount(stored):
            stored["steps"][0]["ingredients"][1]["amount"] = 0.3333

        self.use(recipe(), corrupt=round_amount)
        plan = self.draft()
        plan["steps"][0]["ingredients"][1]["amount"] = 1 / 3
        self.assertIn("saved and verified", self.run_command("apply", self.plan_file(plan), "--go"))

    def test_go_makes_a_backup_first(self):
        self.use(recipe())
        plan = self.draft()
        plan["name"] = "New name"
        self.run_command("apply", self.plan_file(plan), "--go")
        (saved,) = (self.folder / "cache").glob("*.json")
        self.assertEqual(json.loads(saved.read_text())["recipes"][0]["name"], "Chili")

    def test_stops_when_the_recipe_changed_after_the_draft(self):
        fake = self.use(recipe())
        plan = self.draft()
        fake.recipes[9]["updated_at"] = "later"
        self.assertIn("changed in Tandoor", self.fails("apply", self.plan_file(plan), "--go"))
        self.assertEqual(fake.writes, [])

    def test_reports_a_result_that_differs_from_the_plan(self):
        def lose_an_ingredient(stored):
            stored["steps"][0]["ingredients"].pop()

        self.use(recipe(), corrupt=lose_an_ingredient)
        plan = self.draft()
        plan["name"] = "New name"
        message = self.fails("apply", self.plan_file(plan), "--go")
        self.assertIn("VERIFY FAILED", message)
        self.assertIn("-  1 tsp Cumin (ground)", message)

    def test_new_recipe_with_new_food(self):
        fake = self.use()
        plan = {
            "name": "Soup",
            "servings": 2,
            "working_time": 10,
            "source_url": "https://example.com/soup",
            "foods": {
                "miso": {"nutrition": {"kcal": 198, "protein": 12.8, "fat": 6, "carbs": 25.4}, "grams": {"tsp": 6}}
            },
            "steps": [{"instruction": "Stir the miso.", "ingredients": [{"food": "miso", "amount": 2, "unit": "tsp"}]}],
        }
        path = self.plan_file(plan)
        self.assertIn("NEW FOOD miso", self.run_command("apply", path))
        self.assertEqual(fake.writes, [])
        self.assertIn("saved and verified", self.run_command("apply", path, "--go"))
        self.assertEqual(fake.recipes[77]["steps"][0]["ingredients"][0]["food"]["name"], "miso")
        self.assertEqual(fake.foods[-1]["properties"][0]["property_amount"], 198)
        self.assertEqual(fake.conversions[0]["converted_amount"], 6)

    def test_preview_warns_when_an_existing_food_cannot_be_counted(self):
        fake = self.use(recipe())
        fake.foods[0].update(PER_100_G)
        fake.foods[0]["properties"] = [{"property_type": {"name": "Fats"}, "property_amount": 22}]
        path = self.plan_file({**self.draft(), "foods": {}})
        output = self.run_command("apply", path)
        self.assertIn("WARNING Cumin: nutrition is not complete (fat 22)", output)
        self.assertIn("WARNING Cumin: no gram weight for tsp", output)
        self.assertNotIn("gram weight for g", output)

    def test_preview_shows_replaced_nutrition(self):
        fake = self.use()
        fake.foods[0].update(PER_100_G)
        fake.foods[0]["properties"] = [{"property_type": {"name": "Calories"}, "property_amount": 300}]
        new = {"kcal": 375, "protein": 18, "fat": 22, "carbs": 44}
        output = self.run_command("apply", self.plan_file({"foods": {"cumin": {"nutrition": new}}}))
        self.assertIn("Cumin, per 100 g: kcal 300 -> kcal 375, protein 18, fat 22, carbs 44", output)

    def test_new_food_names_a_similar_food(self):
        self.use()
        plan = {
            "name": "Soup",
            "servings": 2,
            "steps": [{"instruction": "Stir.", "ingredients": [{"food": "ground cumin", "amount": 1, "unit": "tsp"}]}],
        }
        self.assertIn("similar: Cumin", self.run_command("apply", self.plan_file(plan)))

    def test_stops_on_same_name_unknown_unit_and_unknown_key(self):
        self.use(recipe())
        self.assertIn("already exists", self.fails("apply", self.plan_file({"name": "chili", "steps": []})))
        steps = [{"instruction": "Stir.", "ingredients": [{"food": "Cumin", "amount": 1, "unit": "spoonful"}]}]
        self.assertIn(
            "unknown unit", self.fails("apply", self.plan_file({"name": "Soup", "servings": 2, "steps": steps}))
        )
        self.assertIn(
            "serving_count", self.fails("apply", self.plan_file({"name": "Soup", "serving_count": 2, "steps": []}))
        )

    def test_stops_when_an_id_is_not_in_the_recipe(self):
        self.use(recipe())
        plan = self.draft()
        plan["steps"][0]["ingredients"][0]["id"] = 12345
        self.assertIn("12345", self.fails("apply", self.plan_file(plan)))

    def test_foods_shows_stored_nutrition_and_grams(self):
        fake = self.use()
        fake.foods[0].update(PER_100_G)
        fake.foods[0]["properties"] = [{"property_type": {"name": "Calories"}, "property_amount": 375.0}]
        fake.conversions = [
            {"food": CUMIN, "base_amount": 2, "base_unit": TSP, "converted_amount": 4.2, "converted_unit": GRAM}
        ]
        self.assertEqual(self.run_command("foods", "cum"), "Cumin (in 0 recipes)\n    kcal 375 | 1 tsp = 2.1 g\n")
        self.assertEqual(self.run_command("foods"), "Cumin\nground turkey\n")

    def test_gram_weight_stored_backwards_is_found(self):
        fake = self.use()
        fake.conversions = [
            {"food": CUMIN, "base_amount": 2, "base_unit": GRAM, "converted_amount": 1, "converted_unit": TSP}
        ]
        self.assertIn("1 tsp = 2 g", self.run_command("foods", "cumin"))

    def test_left_out_fields_keep_their_value(self):
        fake = self.use(recipe(keywords=[{"id": 5, "name": "dinner"}]))
        plan = self.draft()
        for field in ("servings", "source_url", "keywords"):
            del plan[field]
        plan["name"] = "New name"
        self.assertIn("saved and verified", self.run_command("apply", self.plan_file(plan), "--go"))
        self.assertEqual((fake.recipes[9]["servings"], fake.recipes[9]["keywords"]), (4, [{"name": "dinner"}]))

    def test_stops_on_plans_that_would_be_misread(self):
        fake = self.use(recipe())
        plan = self.draft()
        plan["steps"][1]["ingredients"] = [plan["steps"][0]["ingredients"][1]]
        self.assertIn("used twice", self.fails("apply", self.plan_file(plan), "--go"))
        self.assertIn("needs `steps`", self.fails("apply", self.plan_file({"id": 9, "source_url": "x"}), "--go"))
        self.assertIn("servings", self.fails("apply", self.plan_file({"name": "Soup", "steps": []})))
        partial = {"foods": {"Cumin": {"nutrition": {"protein": 5}}}}
        self.assertIn("needs exactly", self.fails("apply", self.plan_file(partial), "--go"))
        self.assertEqual(fake.writes, [])

    def test_foods_that_differ_only_in_case(self):
        fake = self.use(recipe())
        fake.foods.append({"id": 3, "name": "cumin", "properties": []})
        plan = self.draft()
        plan["name"] = "New name"
        self.run_command("apply", self.plan_file(plan), "--go")
        self.assertEqual(fake.recipes[9]["steps"][0]["ingredients"][1]["food"]["id"], 1)
        plan = {"foods": {"CUMIN": {"grams": {"tsp": 2}}}}
        self.assertIn("exact name", self.fails("apply", self.plan_file(plan)))

    def test_food_only_plan(self):
        fake = self.use()
        self.run_command("apply", self.plan_file({"foods": {"Cumin": {"grams": {"tsp": 2.1}}}}), "--go")
        self.assertEqual(fake.writes, [("POST", "unit-conversion/")])

    def test_restore_puts_the_old_recipe_back(self):
        fake = self.use(recipe())
        plan = self.draft()
        plan["steps"] = plan["steps"][:1]
        self.run_command("apply", self.plan_file(plan), "--go")
        (saved,) = (self.folder / "cache").glob("*.json")
        self.assertIn("restored and verified", self.run_command("restore", saved, 9))
        self.assertEqual(len(fake.recipes[9]["steps"]), 2)

    def test_restore_does_not_rename_back(self):
        fake = self.use(recipe(keywords=[{"id": 5, "name": "diner"}]))
        self.run_command("backup")
        (saved,) = (self.folder / "cache").glob("*.json")
        fake.foods[0]["name"] = "Cumin seed"
        self.run_command("restore", saved, 9)
        self.assertEqual(fake.recipes[9]["steps"][0]["ingredients"][1]["food"], {"id": 1, "name": "Cumin seed"})
        self.assertEqual(fake.recipes[9]["keywords"], [{"name": "dinner"}])


class LoginTests(WithFakeTandoor):
    def login(self, token, answers):
        self.patch("request_status", lambda method, path, token: answers[method])
        with mock.patch("getpass.getpass", return_value=token):
            return self.run_command("login")

    def test_missing_token_explains_login(self):
        self.assertIn("tandoor.py login", self.fails("show", 9))

    def test_good_token_is_saved_private_and_not_printed(self):
        output = self.login("tda_secret", {"GET": 200, "PATCH": 404})
        self.assertNotIn("tda_secret", output)
        self.assertEqual(tandoor.TOKEN_FILE.read_text().strip(), "tda_secret")
        self.assertEqual(stat.S_IMODE(tandoor.TOKEN_FILE.stat().st_mode), 0o600)

    def test_wrong_or_read_only_token_keeps_the_old_one(self):
        self.login("tda_old", {"GET": 200, "PATCH": 404})
        for answers, reason in (({"GET": 403}, "rejected"), ({"GET": 200, "PATCH": 403}, "read-only")):
            with self.assertRaises(SystemExit) as stopped:
                self.login("tda_new", answers)
            self.assertIn(reason, str(stopped.exception.code))
            self.assertNotIn("tda_new", str(stopped.exception.code))
        self.assertEqual(tandoor.TOKEN_FILE.read_text().strip(), "tda_old")


if __name__ == "__main__":
    unittest.main()
