from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from collections import defaultdict
from datetime import date, timedelta

# -------------------------
# Basic data classes
# -------------------------

@dataclass
class Ingredient:
   
    name: str                                     # ingredient name
    quantity: float                               # quantity amount for this entry
    unit: str                                     # unit for the quantity
    calories: float = 0.0                         # calories corresponding to the given quantity
    cost: float = 0.0                             # cost corresponding to the given quantity
    category: str = "other"                       # category string (vegetable/meat/dairy/other)

    def scaled(self, factor: float) -> "Ingredient":
        
        # Multiply numeric fields by the scale factor and return a new instance
        return Ingredient(
            name=self.name,
            quantity=self.quantity * factor,
            unit=self.unit,
            calories=self.calories * factor,
            cost=self.cost * factor,
            category=self.category
        )

    def key(self) -> Tuple[str, str]:
        """
        Return a key used for aggregation: (name.lower(), unit).
        This groups same-named ingredients with the same unit together in shopping lists.
        """
        return (self.name.lower(), self.unit)

    def __repr__(self) -> str:
        """Readable representation used in debugging / printing."""
        return f"Ingredient({self.name}, {self.quantity}{self.unit}, {self.calories}cal, ${self.cost:.2f})"


class NutritionInfo:
    
    def __init__(self, recipe: Optional[Recipe] = None):
        # recipe is optional; if provided we compute totals from its ingredients
        self.recipe = recipe
        self._calories = 0.0
        self._protein = 0.0
        self._carbs = 0.0
        self._fat = 0.0
        self._vitamins: Dict[str, float] = {}  # mapping vitamin name -> mg or IU value

        # If a recipe is given at init, compute totals now
        if recipe:
            self._compute_from_recipe(recipe)

    def _compute_from_recipe(self, recipe: "Recipe") -> None:
        
        total_cal = 0.0                                        # accumulator for calories
        for ing in recipe.ingredients_list:                    # iterate recipe's ingredients
            total_cal += ing.calories                          # add ingredient calories
        self._calories = round(total_cal, 2)                   # save rounded total

    @property
    def calories(self) -> float:
        """Total calories property (read-only)."""
        return self._calories

    @property
    def protein(self) -> float:
        """Protein property placeholder (not computed in this simplified model)."""
        return self._protein

    @property
    def carbs(self) -> float:
        """Carbohydrates property placeholder."""
        return self._carbs

    @property
    def fat(self) -> float:
        """Fat property placeholder."""
        return self._fat

    @property
    def vitamins(self) -> Dict[str, float]:
        """Micronutrients dictionary (read-only)."""
        return dict(self._vitamins)


# The Recipe class refers to Ingredient and NutritionInfo; we define it now.
class Recipe:
    
    _counter = 1  # simple counter for auto ids

    def __init__(self,
                 name: str,
                 cuisine: str,
                 ingredients_list: List[Ingredient],
                 instructions: str,
                 prep_time: int,
                 cook_time: int,
                 recipe_id: Optional[str] = None,
                 servings: int = 1):
        # if no recipe_id provided, create a default like R001
        if recipe_id:
            self.recipe_id = recipe_id
        else:
            self.recipe_id = f"R{Recipe._counter:04d}"
            Recipe._counter += 1

        self.name = name                                      # recipe name
        self.cuisine = cuisine                                # cuisine type
        self.ingredients_list: List[Ingredient] = ingredients_list[:]  # shallow copy list
        self.instructions = instructions                      # textual instructions
        self.prep_time = prep_time                            # prep time in minutes
        self.cook_time = cook_time                            # cook time in minutes
        self.servings = servings                              # default number of servings
        self.nutrition = NutritionInfo(self)                  # compute nutrition from ingredients

    def scale(self, desired_servings: int) -> "Recipe":
        """
        Return a new Recipe object scaled for `desired_servings`.
        Quantities, calories and costs of each ingredient scale linearly with servings ratio.
        """
        # compute scale factor relative to stored servings
        factor = desired_servings / max(1, self.servings)
        # produce scaled ingredients list using Ingredient.scaled
        scaled_ings = [ing.scaled(factor) for ing in self.ingredients_list]
        # create a new Recipe instance with scaled ingredients and updated servings
        scaled_recipe = Recipe(
            name=self.name + f" (x{desired_servings})",
            cuisine=self.cuisine,
            ingredients_list=scaled_ings,
            instructions=self.instructions,
            prep_time=self.prep_time,
            cook_time=self.cook_time,
            servings=desired_servings
        )
        return scaled_recipe

    def shopping_fragment(self) -> List[Ingredient]:
        """
        Return list of Ingredients (quantities) required for this recipe - used when aggregating shopping lists.
        """
        return [Ingredient(
            name=ing.name,
            quantity=ing.quantity,
            unit=ing.unit,
            calories=ing.calories,
            cost=ing.cost,
            category=ing.category
        ) for ing in self.ingredients_list]

    def total_cost(self) -> float:
        """
        Sum the cost of all ingredients for this recipe instance (for current serving size).
        """
        total = sum(ing.cost for ing in self.ingredients_list)
        return round(total, 2)

    def __repr__(self) -> str:
        """Readable representation."""
        return f"Recipe({self.recipe_id}, {self.name}, Servings:{self.servings})"


# -------------------------
# MealPlan and User classes
# -------------------------

class MealPlan:
    """
    Represents a weekly meal plan for a user.
    - user: User object owning the plan
    - week_number: integer week-of-year or custom number
    - meals_dict: mapping of day -> {'breakfast':Recipe, 'lunch':Recipe, 'dinner':Recipe}
    """
    def __init__(self, user: "User", week_number: int):
        self.user = user                                    # the User who owns this meal plan
        self.week_number = week_number                      # week index
        # initialize meals for 7 days (Mon-Sun) with empty dicts
        self.meals_dict: Dict[int, Dict[str, Optional[Recipe]]] = {
            day: {"breakfast": None, "lunch": None, "dinner": None} for day in range(7)
        }

    def set_meal(self, day_index: int, meal_type: str, recipe: Recipe) -> None:
        """
        Set a recipe for a given day (0..6) and meal_type ('breakfast'|'lunch'|'dinner').
        """
        # validate day index and meal_type and then set
        if day_index < 0 or day_index > 6:
            raise IndexError("day_index must be 0..6 (Mon..Sun)")
        if meal_type not in ("breakfast", "lunch", "dinner"):
            raise ValueError("meal_type must be 'breakfast', 'lunch' or 'dinner'")
        self.meals_dict[day_index][meal_type] = recipe

    def total_nutrition(self) -> Dict[str, float]:
       
        total_cal = 0.0
        total_cost = 0.0
        # iterate over each day and each meal type
        for day in range(7):
            for meal in ("breakfast", "lunch", "dinner"):
                recipe = self.meals_dict[day].get(meal)
                if recipe:
                    # sum calories and cost from recipe (nutrition totals are precomputed in NutritionInfo)
                    total_cal += recipe.nutrition.calories
                    total_cost += recipe.total_cost()
        # return totals rounded
        return {"calories": round(total_cal, 2), "cost": round(total_cost, 2)}

    def generate_shopping_list(self) -> List[Ingredient]:
        
        agg: Dict[Tuple[str, str], Ingredient] = {}  # key -> aggregated Ingredient
        # iterate through recipes in the week
        for day in range(7):
            for meal in ("breakfast", "lunch", "dinner"):
                recipe = self.meals_dict[day].get(meal)
                if recipe:
                    # gather fragment and aggregate quantities by key
                    for ing in recipe.shopping_fragment():
                        k = ing.key()                         # (name.lower(), unit)
                        if k not in agg:
                            agg[k] = Ingredient(name=ing.name, quantity=ing.quantity, unit=ing.unit, calories=ing.calories, cost=ing.cost, category=ing.category)
                        else:
                            # sum quantity, calories and cost for aggregated items
                            agg[k].quantity += ing.quantity
                            agg[k].calories += ing.calories
                            agg[k].cost += ing.cost
        # return aggregated ingredients as a list
        return list(agg.values())

    def total_cost(self) -> float:
        """
        Calculate total monetary cost for all recipes in the meal plan.
        """
        shopping = self.generate_shopping_list()            # aggregated shopping list
        return round(sum(item.cost for item in shopping), 2)

    def suggest_substitutions(self) -> Dict[str, List[str]]:
        
        # naive substitution map (allergen -> allowed substitutes)
        subs_map: Dict[str, List[str]] = {
            "milk": ["almond milk", "oat milk", "soy milk"],
            "egg": ["applesauce (1/4 cup)", "banana (1/2 mashed)", "flaxseed+water"],
            "peanut": ["almond", "cashew (if not allergic)", "sunflower seeds"],
            "wheat": ["gluten-free flour", "almond flour", "rice flour"],
            "shrimp": ["tofu", "chicken (if allowed)"]
        }
        suggestions: Dict[str, List[str]] = {}
        # flatten ingredients from meals
        for day in range(7):
            for meal in ("breakfast", "lunch", "dinner"):
                recipe = self.meals_dict[day].get(meal)
                if not recipe:
                    continue
                for ing in recipe.ingredients_list:
                    name_lower = ing.name.lower()
                    # if user's allergy matches the ingredient name (or is substring), suggest alternatives
                    for allerg in self.user.allergies:
                        if allerg.lower() in name_lower:
                            if name_lower not in suggestions:
                                # pick suggestions from subs_map if available else empty list
                                suggestions[name_lower] = subs_map.get(allerg.lower(), [])
        return suggestions

    def recommend_recipes(self, available_ingredients: List[Ingredient], all_recipes: List[Recipe], threshold: float = 0.7) -> List[Tuple[Recipe, float]]:
        
        # build pantry map key -> available quantity
        pantry: Dict[Tuple[str, str], float] = defaultdict(float)
        for ing in available_ingredients:
            pantry[ing.key()] += ing.quantity

        candidates: List[Tuple[Recipe, float]] = []
        # evaluate each recipe
        for recipe in all_recipes:
            required_total = 0.0
            available_total = 0.0
            for req in recipe.ingredients_list:
                k = req.key()
                required_total += req.quantity
                available_total += min(pantry.get(k, 0.0), req.quantity)  # only up to required quantity counts
            # avoid division by zero
            score = (available_total / required_total) if required_total > 0 else 0.0
            if score >= threshold:
                candidates.append((recipe, round(score, 2)))
        # sort by score descending
        candidates.sort(key=lambda x: x[1], reverse=True)
        return candidates

    def __repr__(self) -> str:
        """Short info about plan."""
        return f"MealPlan(User:{self.user.name}, Week:{self.week_number})"


class User:
    """
    Represents an app user with preferences, allergies and stored recipes / shopping list.
    """
    def __init__(self, user_id: str, name: str, dietary_preferences: Optional[List[str]] = None, allergies: Optional[List[str]] = None):
        self.user_id = user_id                               # string id
        self.name = name                                     # display name
        self.dietary_preferences = dietary_preferences or [] # e.g., ['vegan','low-carb']
        self.allergies = allergies or []                     # e.g., ['peanut','milk']
        self.favorite_recipes: List[Recipe] = []             # saved favorites
        self.shopping_list: List[Ingredient] = []            # persistent shopping list across sessions
        self.meal_plans: Dict[int, MealPlan] = {}            # map week_number -> MealPlan
        self.weekly_budget_tracker: Dict[int, GroceryBudget] = {}  # week_number -> GroceryBudget

    def add_favorite(self, recipe: Recipe) -> None:
        """Add a recipe to favorites (no duplicates)."""
        if recipe not in self.favorite_recipes:
            self.favorite_recipes.append(recipe)

    def create_meal_plan(self, week_number: int) -> MealPlan:
        """Create or retrieve a MealPlan for a given week and register it."""
        if week_number not in self.meal_plans:
            self.meal_plans[week_number] = MealPlan(self, week_number)
        return self.meal_plans[week_number]

    def set_weekly_budget(self, week_number: int, budget_amount: float) -> None:
        """Create or set grocery budget for a week."""
        gb = self.weekly_budget_tracker.get(week_number)
        if not gb:
            gb = GroceryBudget(week_number, budget_amount)
            self.weekly_budget_tracker[week_number] = gb
        else:
            gb.weekly_budget = budget_amount

    def __repr__(self) -> str:
        return f"User({self.user_id}, {self.name})"

# -------------------------
# Grocery budget tracker
# -------------------------
class GroceryBudget:
   
    def __init__(self, week_number: int, weekly_budget: float):
        self.week_number = week_number
        self.weekly_budget = float(weekly_budget)
        self.spent = 0.0

    def record_purchase(self, amount: float) -> None:
        """Add a purchase amount to spent (positive float)."""
        if amount < 0:
            raise ValueError("Amount must be non-negative")
        self.spent += float(amount)

    def remaining(self) -> float:
        """Return remaining budget (could be negative if overspent)."""
        return round(self.weekly_budget - self.spent, 2)

    def __repr__(self) -> str:
        return f"GroceryBudget(Week:{self.week_number}, Budget:${self.weekly_budget:.2f}, Spent:${self.spent:.2f})"


# -------------------------
# Demonstration / Example
# -------------------------
def demo():
   
    # create sample ingredients (quantities refer to units used in the recipe; calories/cost are for that quantity)
    ing_milk = Ingredient(name="Milk", quantity=200.0, unit="ml", calories=130.0, cost=0.3, category="dairy")
    ing_flour = Ingredient(name="Flour", quantity=200.0, unit="g", calories=730.0, cost=0.4, category="grain")
    ing_egg = Ingredient(name="Egg", quantity=2.0, unit="pcs", calories=155.0, cost=0.5, category="protein")
    ing_banana = Ingredient(name="Banana", quantity=1.0, unit="pcs", calories=105.0, cost=0.2, category="fruit")
    ing_tofu = Ingredient(name="Tofu", quantity=150.0, unit="g", calories=120.0, cost=1.2, category="protein")
    ing_oatmilk = Ingredient(name="Oat Milk", quantity=200.0, unit="ml", calories=90.0, cost=0.5, category="dairy-alternative")

    # create recipes using the ingredients
    pancake = Recipe(
        name="Basic Pancake",
        cuisine="American",
        ingredients_list=[ing_flour, ing_milk, ing_egg, ing_banana],
        instructions="Mix and cook on skillet.",
        prep_time=10,
        cook_time=15,
        servings=2
    )

    tofu_scramble = Recipe(
        name="Tofu Scramble",
        cuisine="Asian",
        ingredients_list=[ing_tofu, ing_milk],
        instructions="Crumble tofu and cook with spices.",
        prep_time=8,
        cook_time=10,
        servings=1
    )

    # create a user with an allergy to milk
    user = User(user_id="U001", name="Sam", dietary_preferences=["vegetarian"], allergies=["milk"])

    # create a weekly meal plan and set some meals
    plan = user.create_meal_plan(week_number=42)
    plan.set_meal(day_index=0, meal_type="breakfast", recipe=pancake)  # Monday breakfast
    plan.set_meal(day_index=1, meal_type="breakfast", recipe=tofu_scramble)  # Tuesday breakfast    
