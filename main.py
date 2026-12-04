from drafter import *
from dataclasses import dataclass
import random
from bakery import assert_equal

@dataclass
class Body_Part:
    name:str
    number:int
    points:int
    limit:int
    
@dataclass
class Weapon:
    name:str
    impact:int
    energy:int
    
@dataclass
class State:
    bones:list[Body_Part]
    organs:list[Body_Part]
    weapon:Weapon
    name:str
    condition:str
    score:int

BONES=[Body_Part("pelvis",1,50,450),Body_Part("foot",2,20,100),Body_Part("leg",2,30,200),Body_Part("arm",2,30,200),
       Body_Part("rib",12,20,50),Body_Part("spine",1,100,300),Body_Part("hand",2,20,100),Body_Part("collarbone",1,70,450),
       Body_Part("skull",1,100,350),Body_Part("neck",1,100,200)]
ORGANS=[Body_Part("brain",1,500,50),Body_Part("liver",1,350,50),Body_Part("lung",2,400,70),Body_Part("kidney",2,300,50),
        Body_Part("heart",1,750,60),Body_Part("eye",2,200,30)]
NO_WEAPON=Weapon("no weapon",0,0)
WEAPONS=[Weapon("bat",4,400),Weapon("sniper",2,1000),Weapon("flamethrower",10,750),Weapon("rocket launcher",6,1000),
         Weapon("nuke",100,100000)]


def reset_state(state:State):
    """
    Resets the game state to its original values.

    Args:
        state (State): The current game state to reset.

    Returns:
        None: The function modifies the state directly.
    """
    state.bones=[]
    state.organs=[]
    for bone in BONES:
        state.bones.append(Body_Part(bone.name,bone.number,bone.points,bone.limit))
    for organ in ORGANS:
        state.organs.append(Body_Part(organ.name,organ.number,organ.points,organ.limit))
    state.weapon=Weapon(NO_WEAPON.name,NO_WEAPON.impact,NO_WEAPON.energy)
    state.condition="alive and well"
    state.score=0

def destroy_organ(organs:list[Body_Part],weapon:Weapon)->int:
    """
    Randomly selects an organ and attempts to destroy it using
    the remaining energy of the weapon.

    Args:
        organs (list[Body_Part]): The list of organs.
        weapon (Weapon): The weapon being used.

    Returns:
        int: The points earned from the selected organ.
    
    This function uses randomization so it is exempt from unit testing.
    """
    score=0
    index=random.randint(0,len(ORGANS)-1)
    if organs[index].limit<=weapon.energy and organs[index].number:
        score+=organs[index].points
        organs[index].number-=1
        weapon.energy-=organs[index].limit
    return score  

def destroy_body(bones:list[Body_Part],organs:list[Body_Part],weapon:Weapon)->int:
    """
    Runs the weapon's impact attempts and calculates the points
    earned from the simulated damage.

    Args:
        bones (list[Body_Part]): The list of bones.
        organs (list[Body_Part]): The list of organs.
        weapon (Weapon): The weapon being used.

    Returns:
        int: The total points earned.
    
    This function uses randomization so it is exempt from unit testing.
    """
    score=0
    while weapon.impact>0:
        weapon.impact-=1
        index=random.randint(0,len(BONES)-1)
        if bones[index].number:
            if bones[index].limit<=weapon.energy:
                score+=bones[index].points
                bones[index].number-=1
            weapon.energy-=bones[index].limit
        else:
            score+=destroy_organ(organs,weapon)
    return score
    
def calculate_score(bones:list[Body_Part],organs:list[Body_Part],weapon:Weapon)->int:
    """
    Calculates the score earned from using a weapon.

    Args:
        bones (list[Body_Part]): The list of bones.
        organs (list[Body_Part]): The list of organs.
        weapon (Weapon): The weapon being used.

    Returns:
        int: The points earned.
    
    This function uses randomization so it is exempt from unit testing.
    """
    score=0
    score+=destroy_body(bones,organs,weapon)
    return score

def total_parts(parts:list[Body_Part])->int:
    """
    Calculates the total number of remaining parts in a list.

    Args:
        parts (list[Body_Part]): A list of body parts.

    Returns:
        int: The sum of the number values of all parts.
    """
    total=0
    for part in parts:
        total+=part.number
    return total

def set_condition(bones:list[Body_Part],organs:list[Body_Part])->str:
    """
    Determines the dummy's condition based on its remaining parts.

    Args:
        bones (list[Body_Part]): The remaining bones.
        organs (list[Body_Part]): The remaining organs.

    Returns:
        str: The condition of the dummy.
    """
    if total_parts(bones)>=total_parts(BONES) and total_parts(organs)>=total_parts(ORGANS):
        return "alive and well"
    elif total_parts(bones)>=total_parts(BONES)//4*3 and total_parts(organs)>=total_parts(ORGANS)//4*3:
        return "bruised and battered"
    elif total_parts(bones)>=total_parts(BONES)//2 and total_parts(organs)>=total_parts(ORGANS)//2:
        return "barely alive"
    elif total_parts(bones)>0 and total_parts(organs)>0:
        return "eviscerated"
    else:
        return "atomized"

def all_num(string:str)->bool:
    """
    Checks whether a string contains only numerical digits.

    Args:
        string (str): The string to check.

    Returns:
        bool: True if the string contains only digits and is
        not empty, otherwise False.
    """
    all_numbers=not string==""
    for character in string:
        all_numbers=all_numbers and character in "0123456789"
    return all_numbers

@route
def index(state:State)->Page:
    """
    Displays the main page of the game.

    Args:
        state (State): The current game state.

    Returns:
        Page: The main game page.
    """
    return Page(state, [
        Header("Kick the Dummy"),
        state.name+" is "+state.condition+"\n",
        TextBox("name","Type name in here"),
        Button("Set Name","set_name"),
        SelectBox("weapon_choice",["bat","sniper","flamethrower","rocket launcher","nuke"]),
        Button("Kick the Dummy","weapon_directory"),
        "\n",
        ])

@route
def set_name(state:State,name:str)->Page:
    """
    Updates the player's name.

    Args:
        state (State): The current game state.
        name (str): The new player name.

    Returns:
        Page: The main page with the updated name.
    """
    state.name=name
    return index(state)

@route
def bat(state:State,num_weapons:str)->Page:
    """
    Displays the bat selection page and asks how many times
    the player wants to use the selected weapon.

    Args:
        state (State): The current game state.
        num_weapons (str): The number of uses entered by the player.

    Returns:
        Page: The weapon page.
    """
    return Page(state, [
        Header("Score: "+str(state.score)),
        state.name+"'s condition: "+state.condition,
        "\n How many times do you want to swing? ",
        TextBox("num_weapons","0"),
        Button("Fire","fire"),
        "\n",
        "hit dummy with "+num_weapons+" swings",
        "\n",
        Button("Back","back"),
        ])

@route
def sniper(state:State,num_weapons:str)->Page:
    """
    Displays the sniper selection page and asks how many times
    the player wants to use the selected weapon.

    Args:
        state (State): The current game state.
        num_weapons (str): The number of uses entered by the player.

    Returns:
        Page: The weapon page.
    """
    return Page(state, [
        Header("Score: "+str(state.score)),
        state.name+"'s condition: "+state.condition,
        "\n How many times do you want to snipe? ",
        TextBox("num_weapons","0"),
        Button("Fire","fire"),
        "\n",
        "hit dummy with "+num_weapons+" bullets",
        "\n",
        Button("Back","back"),
        ])

@route
def flamethrower(state:State,num_weapons:str)->Page:
    """
    Displays the flamethrower selection page and asks how many times
    the player wants to use the selected weapon.

    Args:
        state (State): The current game state.
        num_weapons (str): The number of uses entered by the player.

    Returns:
        Page: The weapon page.
    """
    return Page(state, [
        Header("Score: "+str(state.score)),
        state.name+"'s condition: "+state.condition,
        "\n How much fire do you want to spray? ",
        TextBox("num_weapons","0"),
        Button("Fire","fire"),
        "\n",
        "hit dummy with "+num_weapons+" flames",
        "\n",
        Button("Back","back"),
        ])

@route
def rocket_launcher(state:State,num_weapons:str)->Page:
    """
    Displays the rocket launcher selection page and asks how many times
    the player wants to use the selected weapon.

    Args:
        state (State): The current game state.
        num_weapons (str): The number of uses entered by the player.

    Returns:
        Page: The weapon page.
    """
    return Page(state, [
        Header("Score: "+str(state.score)),
        state.name+"'s condition: "+state.condition,
        "\n How many rockets do you want to fire? ",
        TextBox("num_weapons","0"),
        Button("Fire","fire"),
        "\n",
        "hit dummy with "+num_weapons+" rockets",
        "\n",
        Button("Back","back"),
        ])

@route
def nuke(state:State,num_weapons:str)->Page:
    """
    Displays the nuke selection page and asks how many times
    the player wants to use the selected weapon.

    Args:
        state (State): The current game state.
        num_weapons (str): The number of uses entered by the player.

    Returns:
        Page: The weapon page.
    """
    return Page(state, [
        Header("Score: "+str(state.score)),
        state.name+"'s condition: "+state.condition,
        "\n How many nukes do you want to launch? ",
        TextBox("num_weapons","0"),
        Button("Fire","fire"),
        "\n",
        "hit dummy with "+num_weapons+" nukes",
        "\n",
        Button("Back","back"),
        ])

@route
def weapon_directory(state:State,weapon_choice:str,num_weapons="0")->Page:
    """
    Selects the weapon based on the player's choice and displays
    the corresponding weapon page.

    Args:
        state (State): The current game state.
        weapon_choice (str): The selected weapon's name.
        num_weapons (str): The number of weapon uses.

    Returns:
        Page: The selected weapon page.
    """
    for weapon in WEAPONS:
        if weapon.name==weapon_choice:
            state.weapon=Weapon(weapon.name,weapon.impact,weapon.energy)
    if not all_num(num_weapons):
        num_weapons="0"
    if weapon_choice=="bat":
        return bat(state,num_weapons)
    elif weapon_choice=="sniper":
        return sniper(state,num_weapons)
    elif weapon_choice=="flamethrower":
        return flamethrower(state,num_weapons)
    elif weapon_choice=="rocket launcher":
        return rocket_launcher(state,num_weapons)
    else:
        return nuke(state,num_weapons)
        
@route
def fire(state:State,num_weapons)->Page:
    """
    Processes the number of weapon uses entered by the player,
    updates the score, and recalculates the dummy's condition.

    Args:
        state (State): The current game state.
        num_weapons (str): The number of times to use the weapon.

    Returns:
        Page: The updated weapon page.
    """
    if all_num(num_weapons):
        count=int(num_weapons)
    else:
        count=0
    while count>0:
        count-=1
        weapon=Weapon(state.weapon.name,state.weapon.impact,state.weapon.energy)
        state.score+=calculate_score(state.bones,state.organs,weapon)
    state.condition=set_condition(state.bones,state.organs)
    return weapon_directory(state,state.weapon.name,num_weapons)

@route
def back(state:State)->Page:
    """
    Resets the game and returns the player to the main page.

    Args:
        state (State): The current game state.

    Returns:
        Page: The main page with the reset game state.
    """
    reset_state(state)
    return index(state)

def run_unit_tests():
    """
    Runs the unit tests for all functions.
    This function was created to prevent the use of global variables.
    
    Args:
        None: This function does not take outside arguments for the unit tests.
    Returns:
        None: assert_equal outputs straight to the console.
        
    This function can not be unit tested as it does not take arguments or return anything.
    """
    test_state = State([],[],Weapon("bat", 4, 400),"Test","atomized",100)
    reset_state(test_state)

    assert_equal(test_state.name, "Test")
    assert_equal(test_state.condition, "alive and well")
    assert_equal(test_state.score, 0)
    assert_equal(test_state.weapon, NO_WEAPON)
    assert_equal(total_parts(test_state.bones), total_parts(BONES))
    assert_equal(total_parts(test_state.organs), total_parts(ORGANS))
    
    assert_equal(total_parts([]), 0)
    assert_equal(total_parts([Body_Part("foot", 2, 20, 100),Body_Part("arm", 2, 30, 200)]),4)
    assert_equal(total_parts([Body_Part("rib", 12, 20, 50),Body_Part("skull", 1, 100, 350)]),13)
    
    assert_equal(set_condition(BONES, ORGANS),"alive and well")
    assert_equal(set_condition([], []),"atomized")
    
    assert_equal(all_num("0"), True)
    assert_equal(all_num(""), False)
    assert_equal(all_num("12a"), False)
    
    test_state = State([],[],NO_WEAPON,"Test","alive and well",0)
    test_page = index(test_state)

    assert_equal(test_page.state, test_state)
    
    test_state = State([],[],NO_WEAPON,"no name","alive and well",0)
    test_page = set_name(test_state, "Player")

    assert_equal(test_state.name, "Player")
    assert_equal(test_page.state.name, "Player")
    
    test_state = State([],[],NO_WEAPON,"Player","alive and well",0)

    assert_equal(bat(test_state, "2").state, test_state)
    assert_equal(sniper(test_state, "2").state, test_state)
    assert_equal(rocket_launcher(test_state, "2").state, test_state)
    assert_equal(nuke(test_state, "2").state, test_state)
    
    test_state = State([],[],NO_WEAPON,"Player","alive and well",0)

    weapon_directory(test_state, "bat")
    assert_equal(test_state.weapon, WEAPONS[0])

    weapon_directory(test_state, "sniper")
    assert_equal(test_state.weapon, WEAPONS[1])

    weapon_directory(test_state, "flamethrower")
    assert_equal(test_state.weapon, WEAPONS[2])
    
    weapon_directory(test_state, "rocket launcher")
    assert_equal(test_state.weapon, WEAPONS[3])
    
    weapon_directory(test_state, "nuke")
    assert_equal(test_state.weapon, WEAPONS[4])
    
    test_state = State([Body_Part("pelvis",1,50,450),Body_Part("foot",2,20,100),Body_Part("leg",2,30,200),Body_Part("arm",2,30,200),
       Body_Part("rib",12,20,50),Body_Part("spine",1,100,300),Body_Part("hand",2,20,100),Body_Part("collarbone",1,70,450),
       Body_Part("skull",1,100,350),Body_Part("neck",1,100,200)],
      [Body_Part("brain",1,500,50),Body_Part("liver",1,350,50),Body_Part("lung",2,400,70),Body_Part("kidney",2,300,50),
       Body_Part("heart",1,750,60),Body_Part("eye",2,200,30)],
       Weapon("bat",4,400),"Player","alive and well",0)
    
    fire(test_state, "0")
    assert_equal(test_state.score, 0)
    assert_equal(test_state.condition, "alive and well")
    
    test_state = State([],[],Weapon("bat", 4, 400),"Player","atomized",100)
    test_page = back(test_state)

    assert_equal(test_state.score, 0)
    assert_equal(test_state.condition, "alive and well")
    assert_equal(test_state.weapon, NO_WEAPON)
    assert_equal(total_parts(test_state.bones), total_parts(BONES))
    assert_equal(total_parts(test_state.organs), total_parts(ORGANS))
    assert_equal(test_page.state, test_state)

run_unit_tests()

set_site_information("Braeden Massett","kick the dummy for fun",
                     """
                     OpenAI. (2026). ChatGPT (Nov 16 version) [Large language model].
                     https://chatgpt.com/g/g-6931d553131c81918582eda397a0b233-drafter-tutor/c/6afa966c-5648-83ea-b43a-9b2f10f840b8
                     """
                     ,"planned as a comp sci final project","no links",None)

start_server(State([Body_Part("pelvis",1,50,450),Body_Part("foot",2,20,100),Body_Part("leg",2,30,200),Body_Part("arm",2,30,200),
       Body_Part("rib",12,20,50),Body_Part("spine",1,100,300),Body_Part("hand",2,20,100),Body_Part("collarbone",1,70,450),
       Body_Part("skull",1,100,350),Body_Part("neck",1,100,200)],
      [Body_Part("brain",1,500,50),Body_Part("liver",1,350,50),Body_Part("lung",2,400,70),Body_Part("kidney",2,300,50),
       Body_Part("heart",1,750,60),Body_Part("eye",2,200,30)],
       Weapon(NO_WEAPON.name,NO_WEAPON.impact,NO_WEAPON.energy),"no name","alive and well",0))
