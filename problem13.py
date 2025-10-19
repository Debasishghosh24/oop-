from datetime import datetime, timedelta
from abc import ABC, abstractmethod
from enum import Enum
from typing import List, Optional
import math

# ============ ENUMS FOR STANDARDIZATION ============
class FitnessGoal(Enum):
    """Types of fitness goals"""
    WEIGHT_LOSS = "Weight Loss"         # Reduce body weight
    MUSCLE_GAIN = "Muscle Gain"         # Build muscle mass
    ENDURANCE = "Endurance"             # Improve stamina
    GENERAL_FITNESS = "General Fitness"  # Overall health

class Terrain(Enum):
    """Running terrain types"""
    FLAT = "Flat"
    HILLY = "Hilly"
    TRAIL = "Trail"

class StrokeType(Enum):
    """Swimming stroke types"""
    FREESTYLE = "Freestyle"
    BACKSTROKE = "Backstroke"
    BREASTSTROKE = "Breaststroke"
    BUTTERFLY = "Butterfly"

class MuscleGroup(Enum):
    """Muscle groups trained"""
    CHEST = "Chest"
    BACK = "Back"
    LEGS = "Legs"
    SHOULDERS = "Shoulders"
    ARMS = "Arms"
    ABS = "Abs"
    CARDIO = "Cardio"

class MealTime(Enum):
    """Times of meals"""
    BREAKFAST = "Breakfast"
    LUNCH = "Lunch"
    DINNER = "Dinner"
    SNACK = "Snack"


# ============ EXERCISE CLASS (Composition) ============
class Exercise:
    """Represents a single exercise"""
    
    def __init__(self, name, muscle_group, difficulty, calories_per_minute):
        # Exercise name (e.g., "Push-up", "Bench Press")
        self.name = name
        # Target muscle group (Chest, Legs, etc.)
        self.muscle_group = muscle_group
        # Difficulty level (Easy, Medium, Hard)
        self.difficulty = difficulty
        # Calories burned per minute
        self.calories_per_minute = calories_per_minute
    
    def calculate_calories(self, duration_minutes):
        """Calculate total calories burned for this exercise"""
        # Calories = calories_per_minute × duration
        return self.calories_per_minute * duration_minutes
    
    def __str__(self):
        """Display exercise information"""
        return f"{self.name} ({self.muscle_group.value}) | {self.difficulty} | {self.calories_per_minute} cal/min"


# ============ ABSTRACT WORKOUT CLASS ============
class Workout(ABC):
    """Base class for all workout types"""
    
    # Class variable: all workouts
    all_workouts = []
    
    def __init__(self, date, duration_minutes):
        # Date of workout
        self.date = date
        # Duration in minutes
        self.duration_minutes = duration_minutes
        # Calories burned (calculated by child classes)
        self.calories_burned = 0
        
        # Add to global list
        Workout.all_workouts.append(self)
    
    @abstractmethod
    def calculate_calories_burned(self):
        """Calculate calories - implemented by child classes"""
        pass
    
    def get_intensity_level(self):
        """Determine workout intensity"""
        # Light: < 200 calories/30 min
        # Moderate: 200-400 calories/30 min
        # High: > 400 calories/30 min
        
        cal_per_30min = (self.calories_burned / self.duration_minutes) * 30
        
        if cal_per_30min < 200:
            return "Light"
        elif cal_per_30min < 400:
            return "Moderate"
        else:
            return "High"
    
    def __str__(self):
        """Display workout information"""
        return f"{self.__class__.__name__} | {self.date.strftime('%Y-%m-%d')} | {self.duration_minutes}m | {self.calories_burned:.0f} cal | Intensity: {self.get_intensity_level()}"
    
    def __add__(self, other):
        """Add two workouts to combine stats (operator overloading)"""
        # Create combined workout
        combined = {
            "total_duration": self.duration_minutes + other.duration_minutes,
            "total_calories": self.calories_burned + other.calories_burned,
            "workouts": [self, other]
        }
        return combined


# ============ RUNNING WORKOUT ============
class Running(Workout):
    """Running workout"""
    
    def __init__(self, date, duration_minutes, distance_km, pace_per_km, terrain):
        # Call parent constructor
        super().__init__(date, duration_minutes)
        # Distance covered in km
        self.distance_km = distance_km
        # Pace (minutes per km)
        self.pace_per_km = pace_per_km
        # Terrain type (Flat, Hilly, Trail)
        self.terrain = terrain
        # Calculate calories
        self.calculate_calories_burned()
    
    def calculate_calories_burned(self):
        """Calculate calories burned during running"""
        # Base: 60 calories per km
        base_calories_per_km = 60
        
        # Terrain multiplier: Hilly = 1.3x, Trail = 1.2x, Flat = 1.0x
        terrain_multiplier = {
            Terrain.FLAT: 1.0,
            Terrain.HILLY: 1.3,
            Terrain.TRAIL: 1.2
        }
        
        # Apply multiplier
        multiplier = terrain_multiplier[self.terrain]
        
        # Total calories = distance × base × multiplier
        self.calories_burned = self.distance_km * base_calories_per_km * multiplier
    
    def __str__(self):
        """Display running workout"""
        parent_str = super().__str__()
        return f"🏃 {parent_str} | Distance: {self.distance_km}km | Pace: {self.pace_per_km:.1f}m/km | Terrain: {self.terrain.value}"


# ============ CYCLING WORKOUT ============
class Cycling(Workout):
    """Cycling workout"""
    
    def __init__(self, date, duration_minutes, distance_km, speed_kmh, resistance_level):
        # Call parent constructor
        super().__init__(date, duration_minutes)
        # Distance covered in km
        self.distance_km = distance_km
        # Average speed in km/h
        self.speed_kmh = speed_kmh
        # Resistance level (1-10)
        self.resistance_level = resistance_level
        # Calculate calories
        self.calculate_calories_burned()
    
    def calculate_calories_burned(self):
        """Calculate calories burned during cycling"""
        # Base: 40 calories per km
        base_calories_per_km = 40
        
        # Resistance multiplier: each level adds 5%
        # Level 5 = 1.25x, Level 10 = 1.5x
        resistance_multiplier = 1.0 + (self.resistance_level * 0.05)
        
        # Total calories = distance × base × multiplier
        self.calories_burned = self.distance_km * base_calories_per_km * resistance_multiplier
    
    def __str__(self):
        """Display cycling workout"""
        parent_str = super().__str__()
        return f"🚴 {parent_str} | Distance: {self.distance_km}km | Speed: {self.speed_kmh}km/h | Resistance: {self.resistance_level}/10"


# ============ SWIMMING WORKOUT ============
class Swimming(Workout):
    """Swimming workout"""
    
    def __init__(self, date, duration_minutes, laps, stroke_type, pool_length_m):
        # Call parent constructor
        super().__init__(date, duration_minutes)
        # Number of laps completed
        self.laps = laps
        # Swimming stroke type
        self.stroke_type = stroke_type
        # Pool length in meters
        self.pool_length_m = pool_length_m
        # Calculate calories
        self.calculate_calories_burned()
    
    def calculate_calories_burned(self):
        """Calculate calories burned during swimming"""
        # Base: 10 calories per meter
        distance_meters = self.laps * self.pool_length_m
        base_calories_per_meter = 10
        
        # Stroke multiplier: some strokes burn more
        stroke_multiplier = {
            StrokeType.FREESTYLE: 1.0,
            StrokeType.BACKSTROKE: 0.9,
            StrokeType.BREASTSTROKE: 1.1,
            StrokeType.BUTTERFLY: 1.4  # Most intense
        }
        
        # Apply multiplier
        multiplier = stroke_multiplier[self.stroke_type]
        
        # Total calories = distance × base × multiplier
        self.calories_burned = (distance_meters * base_calories_per_meter * multiplier) / 100
    
    def __str__(self):
        """Display swimming workout"""
        parent_str = super().__str__()
        distance = self.laps * self.pool_length_m
        return f"🏊 {parent_str} | Laps: {self.laps} ({distance}m) | Stroke: {self.stroke_type.value}"


# ============ GYM SESSION WORKOUT (Composition) ============
class GymSession(Workout):
    """Gym session with multiple exercises (Composition)"""
    
    def __init__(self, date, duration_minutes):
        # Call parent constructor
        super().__init__(date, duration_minutes)
        # List of exercises performed (Composition: has-many)
        self.exercises_list = []
        # Total weight lifted in kg
        self.weights_lifted = 0
        # Sets and reps dictionary
        self.sets_reps = {}
    
    def add_exercise(self, exercise, sets, reps, weight_used=0):
        """Add an exercise to gym session"""
        # Add exercise to list
        self.exercises_list.append(exercise)
        
        # Track sets and reps
        key = exercise.name
        self.sets_reps[key] = {"sets": sets, "reps": reps, "weight": weight_used}
        
        # Add to total weight lifted
        self.weights_lifted += weight_used * sets * reps
        
        print(f"✅ Added {exercise.name}: {sets}×{reps} @ {weight_used}kg")
    
    def calculate_calories_burned(self):
        """Calculate total calories for gym session"""
        total_calories = 0
        
        # Estimate: 20 seconds per set (rest + exercise)
        # Average 5 calories per set for strength training
        
        for exercise in self.exercises_list:
            sets = self.sets_reps[exercise.name]["sets"]
            # 5 calories per set is average
            total_calories += sets * 5
        
        # Add 10% for warm-up/cool-down
        total_calories *= 1.1
        
        self.calories_burned = total_calories
    
    def __str__(self):
        """Display gym session"""
        parent_str = super().__str__()
        exercise_count = len(self.exercises_list)
        return f"💪 {parent_str} | Exercises: {exercise_count} | Weight: {self.weights_lifted:.0f}kg"


# ============ NUTRITION LOG CLASS (Composition) ============
class NutritionLog:
    """Tracks food intake for a meal"""
    
    def __init__(self, meal_time, date):
        # When meal was eaten
        self.meal_time = meal_time
        # Date of meal
        self.date = date
        # List of food items eaten
        self.food_items = []
        # Total calories in meal
        self.total_calories = 0
        # Macros (protein/carbs/fat in grams)
        self.macros = {
            "protein_g": 0,
            "carbs_g": 0,
            "fat_g": 0
        }
    
    def add_food(self, food_name, calories, protein_g, carbs_g, fat_g):
        """Add food item to meal"""
        # Create food item dictionary
        food = {
            "name": food_name,
            "calories": calories,
            "protein": protein_g,
            "carbs": carbs_g,
            "fat": fat_g
        }
        
        # Add to food list
        self.food_items.append(food)
        
        # Update totals
        self.total_calories += calories
        self.macros["protein_g"] += protein_g
        self.macros["carbs_g"] += carbs_g
        self.macros["fat_g"] += fat_g
        
        print(f"🍎 Added {food_name}: {calories} cal")
    
    def get_macro_percentages(self):
        """Calculate macro breakdown percentages"""
        # Calories: Protein=4 cal/g, Carbs=4 cal/g, Fat=9 cal/g
        protein_cal = self.macros["protein_g"] * 4
        carbs_cal = self.macros["carbs_g"] * 4
        fat_cal = self.macros["fat_g"] * 9
        
        total_cal = protein_cal + carbs_cal + fat_cal
        
        if total_cal == 0:
            return {"protein": 0, "carbs": 0, "fat": 0}
        
        return {
            "protein": (protein_cal / total_cal) * 100,
            "carbs": (carbs_cal / total_cal) * 100,
            "fat": (fat_cal / total_cal) * 100
        }
    
    def __str__(self):
        """Display nutrition log"""
        macros = self.get_macro_percentages()
        return f"{self.meal_time.value}: {self.total_calories:.0f} cal | P: {macros['protein']:.0f}% | C: {macros['carbs']:.0f}% | F: {macros['fat']:.0f}%"


# ============ USER CLASS ============
class User:
    """Fitness app user"""
    
    # Class variable: all users
    all_users = []
    # Class variable: auto-increment user ID
    user_counter = 100
    
    def __init__(self, name, age, weight_kg, height_cm, fitness_goal):
        # Auto-generate user ID
        User.user_counter += 1
        self.user_id = User.user_counter
        # User's name
        self.name = name
        # Age in years
        self.age = age
        # Current weight in kg
        self.weight_kg = weight_kg
        # Height in cm
        self.height_cm = height_cm
        # Fitness goal (Weight Loss, Muscle Gain, etc.)
        self.fitness_goal = fitness_goal
        # List of all workouts (Composition)
        self.workout_history = []
        # List of nutrition logs (Composition)
        self.nutrition_logs = []
        # Starting weight for tracking progress
        self.starting_weight_kg = weight_kg
        # Starting date
        self.start_date = datetime.now()
        
        # Add to global list
        User.all_users.append(self)
        
        print(f"✅ User '{name}' registered (ID: {self.user_id})")
    
    def calculate_bmi(self):
        """Calculate Body Mass Index"""
        # BMI = weight(kg) / (height(m))²
        height_m = self.height_cm / 100
        bmi = self.weight_kg / (height_m ** 2)
        
        # Determine category
        if bmi < 18.5:
            category = "Underweight"
        elif bmi < 25:
            category = "Normal"
        elif bmi < 30:
            category = "Overweight"
        else:
            category = "Obese"
        
        return bmi, category
    
    def calculate_daily_calorie_intake(self):
        """Calculate recommended daily calorie intake (Mifflin-St Jeor formula)"""
        # Basal Metabolic Rate (BMR)
        # Men: 10×weight + 6.25×height - 5×age + 5
        # Women: 10×weight + 6.25×height - 5×age - 161
        
        bmr = (10 * self.weight_kg) + (6.25 * self.height_cm) - (5 * self.age) - 161
        
        # Activity multiplier: assume moderate activity
        activity_multiplier = 1.55
        
        # Total daily energy expenditure
        tdee = bmr * activity_multiplier
        
        # Adjust for goal
        if self.fitness_goal == FitnessGoal.WEIGHT_LOSS:
            # 500 calorie deficit per day = 0.5kg loss per week
            recommended = tdee - 500
        elif self.fitness_goal == FitnessGoal.MUSCLE_GAIN:
            # 300 calorie surplus per day for muscle growth
            recommended = tdee + 300
        else:
            # General fitness: maintenance
            recommended = tdee
        
        return recommended
    
    def add_workout(self, workout):
        """Add workout to history"""
        # Add to workout list
        self.workout_history.append(workout)
        print(f"✅ Workout recorded for {self.name}")
    
    def add_nutrition_log(self, nutrition_log):
        """Add nutrition log"""
        # Add to nutrition list
        self.nutrition_logs.append(nutrition_log)
    
    def get_weekly_stats(self, end_date=None):
        """Get workout stats for the past week"""
        if end_date is None:
            end_date = datetime.now()
        
        # Calculate week start
        start_date = end_date - timedelta(days=7)
        
        # Filter workouts from past week
        weekly_workouts = [w for w in self.workout_history 
                          if start_date <= w.date <= end_date]
        
        # Calculate totals
        total_duration = sum([w.duration_minutes for w in weekly_workouts])
        total_calories = sum([w.calories_burned for w in weekly_workouts])
        
        return {
            "workouts_count": len(weekly_workouts),
            "total_duration": total_duration,
            "total_calories": total_calories,
            "average_intensity": "Moderate"  # Simplified
        }
    
    def get_monthly_stats(self, end_date=None):
        """Get workout stats for the past month"""
        if end_date is None:
            end_date = datetime.now()
        
        # Calculate month start
        start_date = end_date - timedelta(days=30)
        
        # Filter workouts from past month
        monthly_workouts = [w for w in self.workout_history 
                           if start_date <= w.date <= end_date]
        
        # Calculate totals
        total_duration = sum([w.duration_minutes for w in monthly_workouts])
        total_calories = sum([w.calories_burned for w in monthly_workouts])
        
        return {
            "workouts_count": len(monthly_workouts),
            "total_duration": total_duration,
            "total_calories": total_calories,
            "weight_change": self.starting_weight_kg - self.weight_kg
        }
    
    def generate_weekly_report(self):
        """Generate weekly fitness report"""
        stats = self.get_weekly_stats()
        bmi, category = self.calculate_bmi()
        daily_calories = self.calculate_daily_calorie_intake()
        
        print(f"\n{'='*70}")
        print(f"📊 WEEKLY FITNESS REPORT - {self.name}")
        print(f"{'='*70}")
        print(f"Workouts: {stats['workouts_count']}")
        print(f"Total Duration: {stats['total_duration']} minutes")
        print(f"Total Calories Burned: {stats['total_calories']:.0f}")
        print(f"Average Intensity: {stats['average_intensity']}")
        print(f"\nBody Metrics:")
        print(f"  Weight: {self.weight_kg}kg")
        print(f"  BMI: {bmi:.1f} ({category})")
        print(f"  Daily Calorie Target: {daily_calories:.0f} cal")
        print(f"{'='*70}\n")
    
    def generate_monthly_report(self):
        """Generate monthly fitness report"""
        stats = self.get_monthly_stats()
        bmi, category = self.calculate_bmi()
        
        print(f"\n{'='*70}")
        print(f"📈 MONTHLY FITNESS REPORT - {self.name}")
        print(f"{'='*70}")
        print(f"Workouts: {stats['workouts_count']}")
        print(f"Total Duration: {stats['total_duration']} minutes")
        print(f"Total Calories Burned: {stats['total_calories']:.0f}")
        print(f"Weight Change: {stats['weight_change']:.1f}kg")
        print(f"\nCurrent Status:")
        print(f"  Weight: {self.weight_kg}kg")
        print(f"  BMI: {bmi:.1f} ({category})")
        print(f"  Goal: {self.fitness_goal.value}")
        print(f"{'='*70}\n")
    
    def track_progress(self):
        """Compare current vs previous stats"""
        weight_loss = self.starting_weight_kg - self.weight_kg
        bmi, category = self.calculate_bmi()
        
        print(f"\n{'='*70}")
        print(f"🎯 PROGRESS TRACKING - {self.name}")
        print(f"{'='*70}")
        print(f"Starting Weight: {self.starting_weight_kg}kg")
        print(f"Current Weight: {self.weight_kg}kg")
        print(f"Weight Change: {weight_loss:+.1f}kg")
        print(f"BMI: {bmi:.1f} ({category})")
        print(f"Total Workouts: {len(self.workout_history)}")
        
        # Calculate total calories burned
        total_calories = sum([w.calories_burned for w in self.workout_history])
        print(f"Total Calories Burned: {total_calories:.0f}")
        print(f"{'='*70}\n")
    
    def __str__(self):
        """Display user information"""
        bmi, category = self.calculate_bmi()
        return f"User: {self.name} (ID: {self.user_id}) | Age: {self.age} | Weight: {self.weight_kg}kg | BMI: {bmi:.1f} ({category}) | Goal: {self.fitness_goal.value}"


# ============ DEMO / TEST CODE ============
if __name__ == "__main__":
    print("=" * 70)
    print("💪 FITNESS TRACKING APPLICATION DEMO")
    print("=" * 70)
    
    # Create user
    print("\n--- Creating User ---")
    user1 = User("John Smith", 30, 85, 175, FitnessGoal.WEIGHT_LOSS)
    print(user1)
    
    # Test BMI and calorie calculation
    print(f"\n--- BMI & Calorie Calculation ---")
    bmi, category = user1.calculate_bmi()
    daily_calories = user1.calculate_daily_calorie_intake()
    print(f"BMI: {bmi:.1f} ({category})")
    print(f"Recommended Daily Calories: {daily_calories:.0f}")
    
    # Create exercises
    print(f"\n--- Creating Exercises ---")
    pushups = Exercise("Push-ups", MuscleGroup.CHEST, "Medium", 5)
    squats = Exercise("Squats", MuscleGroup.LEGS, "Hard", 8)
    bench_press = Exercise("Bench Press", MuscleGroup.CHEST, "Hard", 7)
    
    # Test 1: Running Workout
    print(f"\n{'='*70}")
    print("TEST 1: RUNNING WORKOUT")
    print(f"{'='*70}")
    
    run1 = Running(datetime.now(), 30, 5, 6.0, Terrain.FLAT)
    user1.add_workout(run1)
    print(run1)
    
    run2 = Running(datetime.now() - timedelta(days=1), 45, 8, 5.5, Terrain.HILLY)
    user1.add_workout(run2)
    print(run2)
    
    # Test 2: Cycling Workout
    print(f"\n{'='*70}")
    print("TEST 2: CYCLING WORKOUT")
    print(f"{'='*70}")
    
    cycle1 = Cycling(datetime.now() - timedelta(days=2), 60, 20, 25, 5)
    user1.add_workout(cycle1)
    print(cycle1)
    
    # Test 3: Swimming Workout
    print(f"\n{'='*70}")
    print("TEST 3: SWIMMING WORKOUT")
    print(f"{'='*70}")
    
    swim1 = Swimming(datetime.now() - timedelta(days=3), 40, 30, StrokeType.FREESTYLE, 50)
    user1.add_workout(swim1)
    print(swim1)
    
    # Test 4: Gym Session (Composition)
    print(f"\n{'='*70}")
    print("TEST 4: GYM SESSION WITH MULTIPLE EXERCISES")
    print(f"{'='*70}")
    
    gym1 = GymSession(datetime.now() - timedelta(days=4), 90)
    gym1.add_exercise(bench_press, sets=4, reps=8, weight_used=80)
    gym1.add_exercise(squats, sets=3, reps=10, weight_used=100)
    gym1.calculate_calories_burned()
    user1.add_workout(gym1)
    print(gym1)
    
    # Test 5: Operator Overloading (+ to combine workouts)
    print(f"\n{'='*70}")
    print("TEST 5: OPERATOR OVERLOADING - COMBINE WORKOUTS")
    print(f"{'='*70}")
    
    combined = run1 + run2  # Combine two running workouts
    print(f"Combined Workout Stats:")
    print(f"  Total Duration: {combined['total_duration']} minutes")
    print(f"  Total Calories: {combined['total_calories']:.0f}")
    
    # Test 6: Nutrition Logging
    print(f"\n{'='*70}")
    print("TEST 6: NUTRITION LOGGING")
    print(f"{'='*70}")
    
    breakfast = NutritionLog(MealTime.BREAKFAST, datetime.now())
    breakfast.add_food("Oatmeal", 150, 5, 30, 3)
    breakfast.add_food("Banana", 90, 1, 23, 0)
    breakfast.add_food("Almonds", 160, 6, 6, 14)
    
    user1.add_nutrition_log(breakfast)
    print(f"Breakfast: {breakfast}")
    
    lunch = NutritionLog(MealTime.LUNCH, datetime.now())
    lunch.add_food("Chicken Breast", 280, 53, 0, 6)
    lunch.add_food("Brown Rice", 215, 5, 45, 2)
    lunch.add_food("Broccoli", 55, 4, 11, 0)
    
    user1.add_nutrition_log(lunch)
    print(f"Lunch: {lunch}")
    
    # Test 7: Weekly Report
    print(f"\n{'='*70}")
    print("TEST 7: WEEKLY FITNESS REPORT")
    print(f"{'='*70}")
    
    user1.generate_weekly_report()
    
    # Test 8: Monthly Report
    print(f"\n{'='*70}")
    print("TEST 8: MONTHLY FITNESS REPORT")
    print(f"{'='*70}")
    
    user1.generate_monthly_report()
    
    # Test 9: Progress Tracking
    print(f"\n{'='*70}")
    print("TEST 9: PROGRESS TRACKING")
    print(f"{'='*70}")
    
    # Simulate weight loss
    user1.weight_kg = 82
    user1.track_progress()
    
    # Test 10: Display all workouts
    print(f"\n{'='*70}")
    print("TEST 10: ALL WORKOUTS")
    print(f"{'='*70}")
    
    print(f"\nWorkout History for {user1.name}:")
    for i, workout in enumerate(user1.workout_history, 1):
        print(f"{i}. {workout}")
    
    # Test 11: Intensity Levels
    print(f"\n{'='*70}")
    print("TEST 11: WORKOUT INTENSITY LEVELS")
    print(f"{'='*70}")
    
    for workout in user1.workout_history:
        print(f"{workout.__class__.__name__}: {workout.get_intensity_level()} intensity")