import csv
import os
import random

dishes = [
    # Name, Size (0-3), Spiciness (0-3), Sweetness (0-3), Rarity
    ("Ambrosial Applesauce",        0, 0, 2, 2),  # Rarer          
    ("BBQ Basilisk Brisket",        2, 1, 1, 1),           
    ("Chili Con Chimera",           2, 2, 0, 0.8),  # More common              
    ("Displacer Dumplings",         0, 0, 0, 1),
    ("Ettin Eye Eclairs",           1, 0, 4, 1),              
    ("Fiery Formian Fritters",      1, 2, 0, 1),         
    ("Geometric Gelatinous Gateau", 1, 0, 3, 1),    
    ("Honeyed Hydra Hearts",        1, 0, 2, 1),  # Rarer           
    ("Killer Kraken Kebabs",        3, 3, 0, 1),           
    ("Mighty Minotaur Meatballs",   3, 0, 0, 1),     
    ("Opulent Owlbear Omelette",    2, 0, 0, 1),               
    ("Pegasus Pinion Pudding",      1, 0, 1, 1.5),  # Rarer          
    ("Roc Roasted Rare",            4, 0, 0, 0.6),  # More common               
    ("Scorching Salamander Stew",   2, 3, 0, 1),      
    ("Troll Tenderloin Tartare",    1, 0, 0, 1),       
    ("Vicious Vampire Vindaloo",    2, 4, 0, 1),       
    ("Wyvern Wing Wraps",           1, 1, 0, 1),              
]

# keyed by first letter so we can just pass that around.
dish_info = {dish[0][0]: dish for dish in dishes}

# Initialize the log file
LOG_FILE = "feast_log.csv"

def initialize_log():
    """Create the log file with headers, clearing any previous data."""
    headers = [dish[0] for dish in dishes] + ["Total Size", "Total Spiciness", "Total Sweetness", "Base Size", "Base Spiciness", "Base Sweetness", "Overall Score"]
    with open(LOG_FILE, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(headers)

# Initialize log file when module is first run
initialize_log()  

ideal_size = 10
ideal_spiciness = 5
ideal_sweetness = 5

def score_feast(selected_dishes, log_row=True):
    total_size = 0
    total_spiciness = 0
    total_sweetness = 0
    for dish in selected_dishes:
        info = dish_info[dish]
        # there is some randomness to this, 
        # but a dish with 0 in a category will never contribute.
        # there may be variation in how spicy the Chili is
        # but no-one will ever make the eclairs spicy
        if info[1]:
            total_size += info[1] + random.choice([-1, 0, 1])  # add some randomness to size
        if info[2]:
            total_spiciness += info[2] + random.choice([-1, 0, 1])  # add some randomness to spiciness
        if info[3]:
            total_sweetness += info[3] + random.choice([-1, 0, 1])  # add some randomness to sweetness 

    size_score = max(0, ideal_size - abs(ideal_size - total_size))
    spiciness_score = max(0, ideal_spiciness - abs(ideal_spiciness - total_spiciness))
    sweetness_score = max(0, ideal_sweetness - abs(ideal_sweetness - total_sweetness))
    total_score = size_score + spiciness_score + sweetness_score
    
    if log_row:
        # Log the feast to CSV
        row = []
        # Add 1 or 0 for each dish (whether it was selected)
        for dish in dishes:
            row.append(1 if dish[0][0] in selected_dishes else 0)
        
        # Calculate expected averages (base values without randomness)
        base_size = sum(dish_info[dish][1] for dish in selected_dishes)
        base_spiciness = sum(dish_info[dish][2] for dish in selected_dishes)
        base_sweetness = sum(dish_info[dish][3] for dish in selected_dishes)
        
        # Add totals (with randomness), base averages (without randomness), and score
        row.extend([total_size, total_spiciness, total_sweetness, base_size, base_spiciness, base_sweetness, total_score])
        
        with open(LOG_FILE, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(row)
        
    return total_score

def average_score_feast(selected_dishes):
    """
    Calculate the expected average score for a feast selection analytically.
    
    For each stat, we enumerate all possible outcomes from the randomness
    (each contributing dish can add -1, 0, or +1) and calculate the average score.
    
    Args:
        selected_dishes: List of dish first letters
    
    Returns:
        Expected average score
    """
    # Count base stats and number of contributors
    base_size = 0
    base_spiciness = 0
    base_sweetness = 0
    num_size_contributors = 0
    num_spice_contributors = 0
    num_sweet_contributors = 0
    
    for dish in selected_dishes:
        info = dish_info[dish]
        if info[1]:  # Size
            base_size += info[1]
            num_size_contributors += 1
        if info[2]:  # Spiciness
            base_spiciness += info[2]
            num_spice_contributors += 1
        if info[3]:  # Sweetness
            base_sweetness += info[3]
            num_sweet_contributors += 1
    
    def calculate_expected_score_for_stat(base_value, num_contributors, ideal_value):
        """
        Calculate expected score for a single stat.
        
        Each contributor adds -1, 0, or +1 with equal probability (1/3 each).
        We calculate the probability distribution of the total and compute expected score.
        """
        if num_contributors == 0:
            # No contributors means total is 0
            return max(0, ideal_value - abs(ideal_value - base_value))
        
        # Generate probability distribution for the sum of random values
        # We'll use dynamic programming to build up the distribution
        # probs[offset] = probability of getting that offset from base
        max_offset = num_contributors
        probs = {0: 1.0}  # Start with offset 0 (probability 1)
        
        for _ in range(num_contributors):
            new_probs = {}
            for offset, prob in probs.items():
                # Each contributor adds -1, 0, or +1 with probability 1/3
                for delta in [-1, 0, 1]:
                    new_offset = offset + delta
                    new_probs[new_offset] = new_probs.get(new_offset, 0) + prob / 3
            probs = new_probs
        
        # Calculate expected score across all possible outcomes
        expected_score = 0
        for offset, prob in probs.items():
            total_value = base_value + offset
            score = max(0, ideal_value - abs(ideal_value - total_value))
            expected_score += score * prob
        
        return expected_score
    
    # Calculate expected score for each stat
    size_score = calculate_expected_score_for_stat(base_size, num_size_contributors, ideal_size)
    spiciness_score = calculate_expected_score_for_stat(base_spiciness, num_spice_contributors, ideal_spiciness)
    sweetness_score = calculate_expected_score_for_stat(base_sweetness, num_sweet_contributors, ideal_sweetness)
    
    return size_score + spiciness_score + sweetness_score

def find_best_feast_combinations(available_dishes):
    """
    Find the best feast combinations from available dishes.
    
    Tries all possible combinations of the available dishes and finds
    the ones with the highest expected scores.
    
    Args:
        available_dishes: List of dish first letters that are available
        max_dishes: Maximum number of dishes to consider (default 15)
    
    Returns:
        None (prints top 10 combinations)
    """
    
    from itertools import combinations
    
    # Generate all possible non-empty combinations
    all_combinations = []
    for r in range(1, len(available_dishes) + 1):
        for combo in combinations(available_dishes, r):
            all_combinations.append(list(combo))
    
    print(f"Evaluating {len(all_combinations)} possible combinations...")
    
    # Score each combination
    scored_combinations = []
    for combo in all_combinations:
        score = average_score_feast(combo)
        scored_combinations.append((score, combo))
    
    # Sort by score (descending)
    scored_combinations.sort(reverse=True)
    
    # Calculate average performance
    total_score = sum(score for score, _ in scored_combinations)
    average_score = total_score / len(scored_combinations)
    
    print(f"\n=== Overall Statistics ===")
    print(f"Average score across all {len(scored_combinations)} combinations: {average_score:.2f}")
    
    # Print top 10
    print("\n=== Top 10 Feast Combinations ===\n")
    for i, (score, combo) in enumerate(scored_combinations[:10], 1):
        dish_names = [dish_info[letter][0] for letter in combo]
        
        # Calculate stats for this combination
        base_size = 0
        base_spiciness = 0
        base_sweetness = 0
        num_size_contributors = 0
        num_spice_contributors = 0
        num_sweet_contributors = 0
        
        for dish in combo:
            info = dish_info[dish]
            if info[1]:
                base_size += info[1]
                num_size_contributors += 1
            if info[2]:
                base_spiciness += info[2]
                num_spice_contributors += 1
            if info[3]:
                base_sweetness += info[3]
                num_sweet_contributors += 1
        
        print(f"{i}. Score: {score:.2f}")
        print(f"   Dishes ({len(combo)}): {', '.join(dish_names)}")
        print(f"   Size: {base_size} (from {num_size_contributors} dishes) | Spice: {base_spiciness} (from {num_spice_contributors} dishes) | Sweet: {base_sweetness} (from {num_sweet_contributors} dishes)")
        print()

available_dish_letters = [dish[0][0] for dish in dishes]
#available_dish_letters.remove('D') #irrelevant
#find_best_feast_combinations(available_dish_letters)
#assert False
def generate_random_feast_data(num_trials=2000, seed="thanksgiving"):
    """Generate random feast data for training/testing."""
    random.seed(seed)
    
    # Create weighted dish list based on rarity (lower rarity = more common = higher weight)
    dish_weights = [1.0 / dish[4] for dish in dishes]  # Weight is inverse of rarity
    
    for i in range(num_trials):
        num_dishes = random.randint(1,3) + random.randint(1,3) + random.randint(1,3) + random.randint(1,3) - 2
        
        # Use random.choices with weights instead of random.sample
        selected_dishes = random.choices(available_dish_letters, weights=dish_weights, k=num_dishes)
        # Remove duplicates while preserving selection
        selected_dishes = list(dict.fromkeys(selected_dishes))
        
        # Check if total base size is at least 6
        total_base_size = sum(dish_info[dish][1] for dish in selected_dishes)
        if total_base_size < 6:
            continue  # Skip this combination
        
        score = score_feast(selected_dishes, log_row=True)
        #print(f"Trial {i+1}: Score {score:.2f} with dishes {selected_dishes}")

# Uncomment to generate random feast data
#generate_random_feast_data(num_trials=2000)

# Player submissions
submissions = {
    "abstractapplic": list("ABDHKO"),
    "Unknown": list("ABDMOPV"),
    "Unknown Alt": list("ABFGKOP"),
    "James Kamacho": list("AGORTV"),
    "20 1" : list("AHKRS"),
    "20 2" : list("ACHKMR"),
    "20 3" : list("ACHRS"),
    "20 4" : list("DFHOPS"),
    "Sophie" : list("ABCGO"),
    "simon": list("BDGKOPT"),
    "Multicore": list("ABDGRS"),
    "Yonge": list("ABFOP")
}

def evaluate_submission(player_name, selected_dishes):
    """Evaluate a player's submission and print statistics."""
    # Calculate base stats and contributors
    base_size = 0
    base_spiciness = 0
    base_sweetness = 0
    num_size_contributors = 0
    num_spice_contributors = 0
    num_sweet_contributors = 0
    
    for dish in selected_dishes:
        info = dish_info[dish]
        if info[1]:
            base_size += info[1]
            num_size_contributors += 1
        if info[2]:
            base_spiciness += info[2]
            num_spice_contributors += 1
        if info[3]:
            base_sweetness += info[3]
            num_sweet_contributors += 1
    
    # Calculate variance (max possible deviation from base)
    size_variance = num_size_contributors
    spice_variance = num_spice_contributors
    sweet_variance = num_sweet_contributors
    
    # Calculate average score
    avg_score = average_score_feast(selected_dishes)
    
    # Format the submission string
    submission_str = ''.join(selected_dishes)
    
    print(f"{player_name} ({submission_str}): Size {base_size} (+-{size_variance}), Spice {base_spiciness} (+-{spice_variance}), Sweet {base_sweetness} (+-{sweet_variance}), Average Score {avg_score:.3f}")

# Evaluate all submissions
print("=== Player Submission Evaluations ===\n")
for player, dishes in submissions.items():
    evaluate_submission(player, dishes)