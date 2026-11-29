import requests
import urllib.parse
import os
import sys
from dotenv import load_dotenv
from colorama import init, Fore, Style

init(autoreset=True)

load_dotenv()
route_url = "https://graphhopper.com/api/1/route?"
key = os.getenv("GRAPHHOPPER_API_KEY")

def quit_app():
    print(Fore.CYAN + "\n" + "=" * 65)
    print(Fore.CYAN + "   Thank you for using Graphhopper Route Planner. Goodbye!")
    print(Fore.CYAN + "=" * 65 + "\n")
    sys.exit()

if not key:
    print(Fore.RED + "\n[!] API Key missing. Please check your .env file.\n")
    sys.exit()

THICK_LINE = Fore.BLUE + "=" * 65 + Style.RESET_ALL
THIN_LINE = Fore.BLUE + "-" * 65 + Style.RESET_ALL

def geocoding(location, key):
    while location.strip() == "":
        print(Fore.RED + "      [!] Location cannot be empty.")
        location = input(Fore.CYAN + "      ➔ " + Style.RESET_ALL)
    
    geocode_url = "https://graphhopper.com/api/1/geocode?"
    url = geocode_url + urllib.parse.urlencode({"q": location, "limit": "1", "key": key})

    try:
        replydata = requests.get(url, timeout=10)
        replydata.raise_for_status() 
    except requests.exceptions.RequestException as e:
        print(Fore.RED + f"      [!] Network/API Error: {e}")
        return "error", "null", "null", location

    json_data = replydata.json()
    json_status = replydata.status_code

    if json_status == 200 and len(json_data.get("hits", [])) != 0:
        lat = json_data["hits"][0]["point"]["lat"]
        lng = json_data["hits"][0]["point"]["lng"]
        name = json_data["hits"][0]["name"]
        value = json_data["hits"][0].get("osm_value", "Unknown")
        country = json_data["hits"][0].get("country", "")
        state = json_data["hits"][0].get("state", "")

        parts = [p for p in [name, state, country] if p]
        new_loc = ", ".join(parts)

        print(Fore.GREEN + f"      [+] Found: {new_loc} ({value})\n")
    else:
        lat = "null"
        lng = "null"
        new_loc = location
        print(Fore.RED + f"      [!] Could not find '{location}'.\n")

    return json_status, lat, lng, new_loc

def get_valid_location(prompt_label):
    while True:
        print(Fore.WHITE + f"  [?] {prompt_label}")
        loc = input(Fore.CYAN + "   ➔ " + Style.RESET_ALL).strip()
        if loc.lower() in ['quit', 'q']: 
            quit_app()
        result = geocoding(loc, key)
        if result[0] != "error" and result[1] != "null":
            return result

print("\n" + Fore.CYAN + "=" * 65)
print(Fore.CYAN + "                 WELCOME TO GRAPHHOPPER ROUTE PLANNER ")
print(Fore.CYAN + "=" * 65)

while True:
    print("\n" + THICK_LINE)
    print(Fore.YELLOW + "                       NEW ROUTE SETUP                         ")
    print(THICK_LINE)
    
    # 1. Unit Preference
    while True:
        print(Fore.WHITE + "\n  [?] Choose your unit preference (m = miles, k = kilometers, q = quit)")
        unit_pref = input(Fore.CYAN + "   ➔ " + Style.RESET_ALL).lower().strip()
        if unit_pref in ['q', 'quit']: quit_app()
        
        if unit_pref in ['m', 'miles', 'mile']: 
            use_miles = True
            break
        elif unit_pref in ['k', 'km', 'kilometers', 'kilometer']:
            use_miles = False
            break
        print(Fore.RED + "      [!] Invalid input. Please enter 'm' or 'k'.")

    # 2. Vehicle Profile
    while True:
        print(Fore.WHITE + "\n  [?] Choose a vehicle profile (car, bike, foot, or q = quit)")
        v_input = input(Fore.CYAN + "   ➔ " + Style.RESET_ALL).lower().strip()
        if v_input in ['q', 'quit']: quit_app()
        
        if v_input in ['c', 'car']: 
            vehicle = 'car'
            break
        elif v_input in ['b', 'bike', 'bicycle']: 
            vehicle = 'bike'
            break
        elif v_input in ['f', 'foot', 'walk']: 
            vehicle = 'foot'
            break
        print(Fore.RED + "      [!] Invalid profile. Please choose: car, bike, or foot.")

    # 3. Intermediate Stops Count (0 to 3)
    while True:
        print(Fore.WHITE + "\n  [?] How many intermediate stops? (0-3, default = 0, q = quit)")
        stops_input = input(Fore.CYAN + "   ➔ " + Style.RESET_ALL).lower().strip()
        if stops_input in ['q', 'quit']: quit_app()
        
        if stops_input == "":
            num_stops = 0
            break
        elif stops_input.isdigit() and 0 <= int(stops_input) <= 3:
            num_stops = int(stops_input)
            break
        print(Fore.RED + "      [!] Invalid input. Please enter a number between 0 and 3.")

    print("\n" + THIN_LINE + "\n")
    
    # 4. Collect All Waypoints (Origin -> Stops -> Destination)
    waypoints = []
    waypoints.append(get_valid_location("Starting Location (e.g., Manila, or q = quit)"))

    for i in range(1, num_stops + 1):
        waypoints.append(get_valid_location(f"Stop {i} Location (or q = quit)"))

    waypoints.append(get_valid_location("Final Destination (e.g., Baguio, or q = quit)"))

    # 5. Build Multi-Point Query URL
    points_query = "".join([f"&point={wp[1]}%2C{wp[2]}" for wp in waypoints])
    paths_url = route_url + urllib.parse.urlencode({"key": key, "vehicle": vehicle}) + points_query
    
    try:
        paths_reply = requests.get(paths_url, timeout=10)
        paths_reply.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(Fore.RED + f"\n[!] Routing failed: {e}")
        continue

    paths_status = paths_reply.status_code
    paths_data = paths_reply.json()

    # Build full route breadcrumb string (Origin ➔ Stop 1 ➔ ... ➔ Destination)
    route_chain = " ➔ ".join([wp[3] for wp in waypoints])

    print("\n" + THICK_LINE)
    print(Fore.CYAN + f" NAVIGATION: {route_chain}")
    print(THICK_LINE)

    if paths_status == 200:
        distance_m = paths_data["paths"][0]["distance"]
        time_ms = paths_data["paths"][0]["time"]
        
        miles = (distance_m / 1000) / 1.60934
        km = distance_m / 1000
        
        sec = int(time_ms / 1000 % 60)
        min = int(time_ms / 1000 / 60 % 60)
        hr = int(time_ms / 1000 / 60 / 60)

        if use_miles:
            print(Fore.YELLOW + f" VEHICLE: {vehicle.upper():<6} | STOPS: {num_stops} | DISTANCE: {miles:.1f} mi | TIME: {hr:02d}:{min:02d}:{sec:02d}")
        else:
            print(Fore.YELLOW + f" VEHICLE: {vehicle.upper():<6} | STOPS: {num_stops} | DISTANCE: {km:.1f} km | TIME: {hr:02d}:{min:02d}:{sec:02d}")
            
        print(THIN_LINE)
        
        for step in paths_data["paths"][0]["instructions"]:
            path = step["text"]
            step_distance_m = step["distance"]
            
            if use_miles:
                step_dist = step_distance_m / 1000 / 1.60934
                unit = "mi"
            else:
                if step_distance_m < 1000:
                    step_dist = step_distance_m
                    unit = "m"
                else:
                    step_dist = step_distance_m / 1000
                    unit = "km"
                
            print(Fore.WHITE + f"  • {path:<45} " + Fore.LIGHTBLACK_EX + f"({step_dist:.1f} {unit})")
            
        print(THICK_LINE)
    else:
        print(Fore.RED + " [!] Routing error: " + paths_data.get("message", "Unknown error"))