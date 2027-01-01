---
name: managing-tandoor-recipes
description: Use when asked to add, import, fix, clean up, check or compare recipes in Tandoor (tandoor.local.dynabase.nl), or to change their ingredients, amounts, units, steps, source links, food names, calories or nutrition, and when the Tandoor API token is missing, expired or refused (401/403).
---

# Managing Tandoor Recipes

## Overview

Diego cooks from Tandoor step by step, on a phone, with a changing number of portions. So each step lists the ingredients that it uses, and every amount is an ingredient, because Tandoor scales ingredients but not step text.

**Every write has a stop: show the plan, then wait for Diego's "go".** This holds for a new recipe, a one-word fix and a request that already says "add" or "fix". The request starts the plan; only his answer to the plan approves it. Reading and checking need no approval.

Write your own code for the API. Keep it in a temporary folder, not in this repo.

## Workflow

1. **Read.** Test that the token may write (see Token), so the job does not fail after the "go". New recipe: the page or text, and check that no recipe has that name yet. Existing recipe: `GET` it. Also load the foods, units and gram weights, to reuse what exists.
2. **Show Diego the plan and stop.** Give each step with its ingredients (for a change: old → new), everything that is removed, new foods, changed nutrition (old → new), calories per portion (calculate them; the server does so only after saving), and your guesses. Put open questions here too. End your turn.
3. **Back up** after his "go": save the current JSON of each recipe, food and conversion that you will change to `~/.cache/tandoor/`. Stop if a recipe's `updated_at` changed since you read it.
4. **Write** exactly the approved plan. If the plan must change, show it again.
5. **Verify:** `GET` the result and compare it in code with the plan: every step, ingredient, amount, unit and note, and the other fields. Ignore `updated_at`, `food_properties` and `instructions_markdown`; the server computes them. Amounts are rounded to 4 decimals.
6. **Report** the link (`/recipe/<id>`), calories per portion, and what is still missing. If the check fails, show the difference and offer to put the backup back.

## API facts

Base: `https://tandoor.local.dynabase.nl/api/`, header `Authorization: Bearer <token>`. Schema: `/openapi/?format=json`. Lists are paged: `?page_size=200&page=<n>`, until `next` is null.

| Need | Call |
|------|------|
| Recipes | `recipe/`, full recipe at `recipe/<id>/`, number that use a food: `count` of `recipe/?foods=<food id>&page_size=1` |
| Create or change a recipe | `POST recipe/`, `PATCH recipe/<id>/` |
| Change one ingredient or one step text | `PATCH ingredient/<id>/`, `PATCH step/<id>/` |
| Foods, units, keywords | `food/`, `unit/`, `keyword/` |
| Gram weights | `unit-conversion/` |
| Nutrition types | `property-type/` (Calories, Proteins, Fats, Carbohydrates) |

- **`steps` is replaced as a whole.** A step or ingredient that you leave out is removed. Send the full list, and keep the `id` of each step and ingredient, also when an ingredient moves to another step. New rows have no `id`. Use each `id` once.
- **Nested objects are written back.** Food id 1 sent with another name renames that food in every recipe. Send foods, units and keywords as `{"id", "name"}` with their current names, also when you put back an old backup.
- An ingredient needs `food`, `unit`, `amount`, `note`, `order`, `is_header`, `no_amount`.
- **Nutrition of a food:** `POST food/` or `PATCH food/<id>/` with `properties` (`property_type`, `property_amount`; keep existing `id`s), `properties_food_amount: 100` and `properties_food_unit` = g.
- **Gram weight:** `POST unit-conversion/` with `base_amount: 1`, `base_unit`, `converted_amount: <grams>`, `converted_unit` = g, and `food`. Look for an existing one first; it can be stored backwards (g → cup).
- **Calories:** `food_properties` on the recipe holds `total_value` per type; divide by `servings`. A food without nutrition or a gram weight for its unit is left out, and `missing_value` is true. An ingredient with an amount but no unit is skipped without any flag.
- Few requests at the same time (about 4).

## Conventions

- **Place:** every ingredient, also cooking water, sits on the step that uses it. Used in two steps: two rows, each with its own amount. Cut first and cooked later: on the cutting step only.
- **Units:** metric, cup, tbsp and tsp. Convert pounds, ounces, inches and Fahrenheit, in the text too. Round to handy numbers (1 lb = 450 g, 400°F = 200°C). Counted items use `pcs`, or a size such as `small` if the food has a gram weight for it; garlic uses `cloves`.
- **Food names:** search the existing foods first, and use the name that most recipes use. "ground" (spices), "chopped" and "red" go in `note`. Some foods exist twice.
- **To taste:** amount 0 with the note `to taste`. An amount that you guessed gets the note `estimate`.
- **Text:** no amounts, no advertising, no "Enjoy!" step.
- **Times:** active time in `working_time`, pure waiting in `waiting_time`. If the source gives only a total, use it as `working_time`. If it gives none, put in an estimate and name it as a guess in the plan.
- **Keywords:** use ones that other recipes have.
- **Link:** the original page in `source_url`. Recipes 30, 32 and 43 have none, and Diego said to leave them. For any other recipe without a link, ask.
- **Nutrition:** each food needs all four values per 100 g, and a gram weight for *each* unit that recipes use with it. Do not count on Tandoor to derive cup from tbsp. Name a weight that you estimated as a guess in the plan.

To check recipes, test each one against these conventions and report what you find. For a check of all recipes, also look for foods with almost the same name.

## Sources

- **USDA** has nutrition and gram weights, free and without a key: https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip (6 MB; keep it in `~/.cache/tandoor/`). Files: `food.csv`, `food_portion.csv`, `food_nutrient.csv` with nutrient ids 1008 kcal, 1003 protein, 1004 fat, 1005 carbs. Use raw values for raw weights, and store the USDA id in the food's `fdc_id`.
- **Mealime** keeps spice amounts in the page source, not in the ingredient list: each step has a `"primary_message"` and a `"secondary_message"` with the amounts for that step. `"nutrition"` holds the values per portion; most recipes fall within 15% of it. The site announced that it closes, so a page can be gone.
- If a site blocks you (403), ask Diego for the text.

## Token

The token is in `~/.config/tandoor/token`. Let your code read the file. Never print the token, put it in a command, or ask for it in chat.

If the file is missing, or the API answers 401 or 403, the token is missing, wrong, expired or read-only. Give Diego these steps and wait:

1. Open https://tandoor.local.dynabase.nl > Settings > API. Make a token with the scope `read write`.
2. Run this in your own terminal, paste the token (it stays hidden) and press Enter:

```bash
bash -c 'mkdir -p ~/.config/tandoor && cd ~/.config/tandoor && read -rsp "Token: " t && touch token && chmod 600 token && echo "$t" > token && echo saved'
```

To test a token: `GET recipe/?page_size=1` must give 200, and `PATCH recipe/0/` with `{}` must give 404. That recipe never exists, so nothing changes; 403 means that the token is read-only.

## Common mistakes

- Writing because "he asked me to add it". That is the request, not the approval.
- Trusting the answer of the write call. Read the recipe again and compare.
- Guessing nutrition or gram weights from memory without saying so.
- Testing on a real recipe. Make a `ZZ TEST` recipe and delete it afterwards, with its foods.
