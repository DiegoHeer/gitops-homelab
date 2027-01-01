---
name: managing-tandoor-recipes
description: Use when asked to add, import, fix, clean up, check or compare recipes in Tandoor (tandoor.local.dynabase.nl), or to change their ingredients, amounts, units, steps, source links, food names, calories or nutrition, and when the Tandoor API token is missing, expired or refused (401/403).
---

# Managing Tandoor Recipes

## Overview

Diego cooks from Tandoor step by step, on a phone, with a changing number of portions. So each step lists the ingredients that it uses, and every amount is an ingredient, because Tandoor scales ingredients but not step text.

**Every write has a stop: show the plan, then wait for Diego's "go".** This holds for a new recipe, a one-word fix and a request that already says "add" or "fix". The request starts the plan; only his answer to the plan approves it. Reading and checking need no approval.

Use `scripts/tandoor.py` for all writes. It previews, backs up to `~/.cache/tandoor/`, saves, and compares the result with the plan.

## Quick reference

From the repo root, `T="python3 .claude/skills/managing-tandoor-recipes/scripts/tandoor.py"`

| Need | Command |
|------|---------|
| Recipe ids | `$T list` |
| Read one, with calories per portion | `$T show <id>` |
| Find problems in some or all recipes | `$T check [<id>...]` |
| Existing food names; with text also how many recipes use each, nutrition and gram weights | `$T foods [<text>]` |
| Nutrition and gram weights (USDA) | `$T usda "<words>"` |
| Editable plan of a recipe | `$T draft <id> > <plan.json>` |
| Preview, then save | `$T apply <plan.json>`, then the same with `--go` |
| Undo a recipe change | `$T restore <backup file> <id>` |
| Back up everything, before changing many recipes | `$T backup` |

## Workflow

1. **Get the recipe.** New: read the page or text. Existing: `show`, `check`, then `draft`.
2. **Write the plan file** in a temporary folder, by the conventions below.
3. **Preview** with `apply <plan.json>`. Solve each `WARNING`: add the missing nutrition or gram weight to `foods`.
4. **Show Diego the plan and stop.** Give the steps with their ingredients (for a change: old → new), new foods, and your guesses. Put open questions here too, such as a missing cooking time. End your turn.
5. After his "go": `apply <plan.json> --go`. Changed the plan after his "go"? Show it again.
6. **Report** the link that it prints, and what is under `still to look at`. On `VERIFY FAILED`, show the difference and the `restore` command. For a new recipe there is no older version, so ask before you delete it.

## Plan file

```json
{
  "name": "Turkey Chili",
  "servings": 4, "working_time": 35, "waiting_time": 0,
  "source_url": "https://example.com/turkey-chili",
  "keywords": ["dinner"],
  "foods": {
    "ground turkey": {"fdc_id": 171505, "grams": {"cup": 220}}
  },
  "steps": [
    {"instruction": "Brown the turkey with the cumin.", "ingredients": [
      {"food": "ground turkey", "amount": 450, "unit": "g"},
      {"food": "Cumin", "amount": 1, "unit": "tsp", "note": "ground"}
    ]}
  ]
}
```

- `foods` holds only foods that need nutrition or gram weights. `fdc_id` fills in the USDA values. Without a USDA match, use `"nutrition": {"kcal": 0, "protein": 0, "fat": 0, "carbs": 0}` per 100 g. A plan may hold only `foods`. `restore` does not undo food changes: put the old values, shown in the preview, in a new plan.
- A draft has `id` on the recipe, steps and ingredients. Keep them, also when an ingredient moves to another step. New rows have no `id`. **A row or step that you leave out is removed.**

## Conventions

- **Place:** an ingredient sits on the step that uses it. Used in two steps: two rows, each with its own amount. Cut first and cooked later: on the cutting step only.
- **Units:** metric, cup, tbsp and tsp. Convert pounds, ounces, inches and Fahrenheit, in the text too. Round to handy numbers (1 lb = 450 g, 400°F = 200°C). Counted items use `pcs`; garlic uses `cloves`.
- **Food names:** use the name that `foods` shows, and prefer the one that most recipes use. "ground", "chopped" and "red" go in `note`. Some foods exist twice; the preview lists similar names for each new food.
- **To taste:** amount 0 with the note `to taste`. An amount that you guessed gets the note `estimate`.
- **Text:** no amounts, no advertising, no "Enjoy!" step.
- **Times:** active time in `working_time`, pure waiting in `waiting_time`. If the source gives none, put in an estimate and name it as a guess in the plan.
- **Keywords:** use ones that other recipes have.
- **Link:** the original page in `source_url`. Recipes 30, 32 and 43 have none, and Diego said to leave them.
- **Nutrition:** each food needs values per 100 g and a gram weight for *each* unit that recipes use with it. Tandoor does not derive cup from tbsp. Take both from `usda`; use raw values for raw weights. Mark a weight that you estimated as a guess in the plan.

## Mealime recipes

Spice amounts are not in the ingredient list but in the page source: each step has a `"primary_message"` and a `"secondary_message"` with the amounts for that step. `"nutrition"` holds the values per portion; compare them with `show` (most recipes fall within 15%). The site announced that it closes, so a page can be gone. If a site blocks you (403), ask Diego for the text.

## Token

The script reads `~/.config/tandoor/token`. When it says that the token is missing or refused, give Diego these steps, with the full path of the script, and wait:

1. Open https://tandoor.local.dynabase.nl > Settings > API. Make a token with the scope `read write`.
2. In your own terminal, run `python3 <full path>/scripts/tandoor.py login`.
3. Paste the token and press Enter. It stays hidden. The command tests it and saves it.

Never ask for the token in chat, print it, or put it in a command.

## Common mistakes

- Running `--go` because "he asked me to add it". That is the request, not the approval.
- Writing with your own API call. A nested food with the wrong name renames that food in every recipe, and a step that you leave out is deleted.
- Guessing nutrition or gram weights from memory without saying so.
- Testing on a real recipe. Make a `ZZ TEST` recipe and delete it afterwards, with its foods.
