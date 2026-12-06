from drafter import *
from dataclasses import dataclass
from bakery import assert_equal

import numpy as np
from scipy.stats import linregress

set_site_information(
    author="marchlik@udel.edu",
    description="""A golf performance website that tracks shots and analyzes performance.""",
    sources=["NumPy", "SciPy", "Drafter"],
    planning=["Golf Performance Tracker"],
    links=[]
)
set_website_title("Golf Performance Tracker")
set_website_framed(False)
#hide_debug_information()

@dataclass
class Shot:
    """Stores information about one golf shot.

    carry_distance: Distance traveled in air, in yards.
    roll_out: added distance after ball landed and rolled, in yards.
    ball_speed: Speed of the ball, in miles per hour.
    """
    carry_distance: float
    roll_out: float
    ball_speed: float

@dataclass
class GolfClub:
    """Stores a club and the recorded shot.

    name: Specific name of the club.
    category: what type of club it is.
    shots: list of shots recorded using that club.
    """
    name: str
    category: str
    shots: list[Shot]
    
@dataclass
class Info:
    """Stores the golfer's information and progress.

    golfers_name: Name of the golfer.
    clubs: list of golf clubs.
    practice_sessions:  number of sessions completed.
    message: feedback that is displayed to the golfer.
    """
    golfers_name: str
    clubs: list[GolfClub]
    practice_sessions: int
    message: str
    
def calculate_average(club: GolfClub) -> float:
    """Calculates the average carry distance for a club."""
    
    if len(club.shots) == 0:
        return 0.0
    distances = np.array(
        [shot.carry_distance for shot in club.shots]
    )
    return float(np.mean(distances))

def calculate_consistency(club: GolfClub) -> float:
    """Calculates the standard deviation of shot distances."""
    
    if len(club.shots) < 2:
        return 0.0
    
    distances = np.array(
        [shot.carry_distance for shot in club.shots]
    )
    return float(np.std(distances))

def calculate_total_shots(clubs: list[GolfClub]) -> int:
    """Counts all the recorded shots."""
    
    total = 0
    
    for club in clubs:
        total += len(club.shots)
    return total

def calculate_furthest_shot(club: GolfClub) -> float:
    """Finds the longest recorded total shot distance."""
    
    if len(club.shots) == 0:
        return 0.0
    
    distances = np.array(
        [shot.carry_distance + shot.roll_out for shot in club.shots]
    )
    return float(np.max(distances))

def analyze_performance(clubs: list[GolfClub]) -> str:
    """Uses SciPy to analyze ball speed and carry distance."""
    
    speeds = []
    distances = []
    
    for club in clubs:
        for shot in club.shots:
            speeds.append(shot.ball_speed)
            distances.append(shot.carry_distance)
            
    if len(speeds) < 2:
        return "Record more shots to analyze performance."
        
    if len(set(speeds)) < 2:
        return "More ball speeds are needed for analysis."
        
    result = linregress(speeds, distances)
        
    return (
        "Ball speed and carry distance correlation: "
        + str(round(result.rvalue, 3))
    )

@route
def index(state: Info) -> Page:
    """Displays the main golf dashboard home page."""
    
    total_shots = calculate_total_shots(state.clubs)
    
    return Page(state, [
        Header("Golf Performance Tracker"),
        
        "Welcome, " + state.golfers_name + "!",
        "Track your shots and improve your game and performance.",
        
        "Update Golfer Name:",
        TextBox("golfers_name", state.golfers_name),
        Button("Save Name", save_name),
        
        Header("Your Progress"),
        
        "Clubs in Bag: " + str(len(state.clubs)),
        "Total Shots Recorded: " + str(total_shots),
        "Practice Sessions: " + str(state.practice_sessions),
        
        Header("Navigation"),
        
        Button("My Golf Clubs", my_clubs),
        Button("Add a Golf Club", add_club_form),
        Button("Record a Shot", record_shot_form),
        Button("Performance Analysis", performance),
        Button("Start Practice Session", start_practice),
        
        state.message
    ])

@route
def save_name(state: Info, golfers_name: str) -> Page:
    """Updates the golfer's name."""
    
    golfers_name = golfers_name.strip()
    
    if golfers_name == "":
        state.message = "Please enter a name."
        return index(state)
    
    state.golfers_name = golfers_name
    state.message = "Golfer Information updated."
    
    return index(state)

@route
def add_club_form(state: Info) -> Page:
    """Displays the golf club registration form."""
    
    return Page(state, [
        Header("Add a Golf Club"),
        
        "Club Name:",
        TextBox("name", ""),
        
        "Club Type:",
        SelectBox(
            "category",
            ["Driver", "Wood", "Hybrid", "Iron", "Wedge", "Putter"]
        ),
        
        Button("Add Club", save_club),
        Button("Return to Dashboard", index)
    ])

@route
def save_club(
    state: Info,
    name: str,
    category: str
) -> Page:
    """Creates a new golf club."""
    
    name = name.strip()
    
    if name == "":
        state.message = "Club name cannot be blank."
        return add_club_form(state)
    
    for club in state.clubs:
        if club.name.lower() == name.lower():
            state.message = "That club already exists."
            return add_club_form(state)
        
    new_club = GolfClub(
        name,
        category,
        []
    )
    
    state.clubs.append(new_club)
    
    state.message = name + " was added to your bag."
    
    return my_clubs(state)

@route
def my_clubs(state: Info) -> Page:
    """Displays the golfer's clubs and their performance."""
    
    content = [
        Header("My Golf Clubs"),
        "Number of Clubs: " + str(len(state.clubs)),
        Button("Add Club", add_club_form),
        Button("Record Shot", record_shot_form),
        Button("Dashboard", index)
    ]
    if len(state.clubs) == 0:
        content.append("Your golf bag is currently empty.")
    else:
        for club in state.clubs:
            content.append(Header(club.name))
            
            content.append("Type: " + club.category)
            
            content.append(
                "Shots Recorded: " + str(len(club.shots))
            )
            
            content.append(
                "Average Carry: "
                + str(round(calculate_average(club), 2))
                + " yards"
            )
            
            content.append(
                "Best Shot: "
                + str(round(calculate_furthest_shot(club), 2))
                + " yards"
            )
            
            content.append(
                "Distance Consistency: "
                + str(round(calculate_consistency(club), 2))
            )
    content.append(state.message)
        
    return Page(state, content)

@route
def record_shot_form(state: Info) -> Page:
    """Displays the form to record a shot."""
    
    if len(state.clubs) == 0:
        return Page(state, [
            Header("Record a Shot"),
            "You must add a golf club first.",
            Button("Add Golf Club", add_club_form),
            Button("Dashboard", index)
        ])
    club_names = [club.name for club in state.clubs]
    
    return Page(state, [
        Header("Record a Golf Shot"),
        "Select Golf Club",
        SelectBox("club_name", club_names),
        
        "Carry Distance (yards):",
        TextBox("distance", "150"),
        
        "Roll Out (yards):",
        TextBox("roll_out", "10"),
        
        "Ball Speed (mph):",
        TextBox("speed", "100"),
        
        Button("Save Shot", save_shot),
        Button("Cancel", index)
    ])

@route
def save_shot(
    state: Info,
    club_name: str,
    distance: str,
    roll_out: str,
    speed: str
) -> Page:
    """Saves a new shot to the selected club."""
    
    try:
        carry_distance = float(distance)
        roll_out = float(roll_out)
        ball_speed = float(speed)
    except ValueError:
        state.message = "Please enter valid numbers."
        return record_shot_form(state)
    
    if carry_distance <= 0 or roll_out < 0 or ball_speed <= 0:
        state.message = "Invalid distance or speed."
        return record_shot_form(state)
    
    for club in state.clubs:
        if club.name == club_name:
            
            new_shot = Shot(
                carry_distance,
                roll_out,
                ball_speed
            )
            
            club.shots.append(new_shot)
            
            state.message = (
                "Shot successfully recorded for "
                + club.name + "."
            )
            return my_clubs(state)
    state.message = "Golf club not found."
    return record_shot_form(state)

@route
def start_practice(state: Info) -> Page:
    """Records a new practice session."""
    
    state.practice_sessions += 1
    
    state.message = (
        "Practice session "
        + str(state.practice_sessions)
        + " started!"
    )
    return index(state)

@route
def performance(state: Info) -> Page:
    """Displays overall golf performance."""
    
    content = [
        Header("Performance Analysis"),
        
        "Total Clubs: " + str(len(state.clubs)),
        
        "Total Shots: " + str(calculate_total_shots(state.clubs)),
        
        "Practice Sessions: "
        + str(state.practice_sessions),
        
        Header("Club Performance")
    ]
    
    if len(state.clubs) == 0:
        content.append("Add some golf clubs to see your performance.")
    else:
        for club in state.clubs:
            content.append(
                club.name + ": "
                + str(round(calculate_average(club), 2))
                + " yard average"
            )
        
            content.append(
                "Standard Deviation: "
                + str(round(calculate_consistency(club), 2))
                + " yards"
            )
    content.append(Header("Ball Speed Analysis"))
    
    content.append(analyze_performance(state.clubs))
    
    content.append(Button("My Clubs", my_clubs))
    content.append(Button("Dashboard", index))
    
    return Page(state, content)

#unit tests

test_club = GolfClub(
    "7 Iron",
    "Iron",
    [
        Shot(160, 10, 110),
        Shot(155, 8, 108),
        Shot(165, 12, 112)
    ]
)

assert_equal(calculate_average(test_club), 160.0)
assert_equal(round(calculate_consistency(test_club), 2), 4.08)
assert_equal(analyze_performance([test_club]),
             "Ball speed and carry distance correlation: 1.0")
assert_equal(calculate_furthest_shot(test_club), 177.0)
assert_equal(calculate_total_shots([test_club]), 3)
assert_equal(calculate_average(GolfClub("Driver", "Driver", [])), 0.0)
assert_equal(calculate_total_shots([]), 0)

test_state = Info("Golfer", [], 0, "")

save_club(test_state, "Driver", "Driver")
assert_equal(len(test_state.clubs), 1)

save_shot(test_state, "Driver", "235", "26", "120")
assert_equal(len(test_state.clubs[0].shots), 1)
assert_equal(test_state.clubs[0].shots[0].carry_distance, 235.0)
assert_equal(test_state.clubs[0].shots[0].roll_out, 26.0)
assert_equal(test_state.clubs[0].shots[0].ball_speed, 120.0)

assert_equal(calculate_furthest_shot(test_state.clubs[0]), 261.0)

start_practice(test_state)
assert_equal(test_state.practice_sessions, 1)

start_server(Info(
    "Golfer",
    [],
    0,
    "Welcome to your Golf Performance Tracker! Let's improve your game!"
))
