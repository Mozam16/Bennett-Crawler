import requests
from bs4 import BeautifulSoup
import pandas as pd

url = "https://listofdeaths.fandom.com/wiki/The_Vampire_Diaries"
response = requests.get(url)
soup = BeautifulSoup(response.text, "html.parser")

data = []

# To find all list items (characters deaths)
items = soup.find_all("li")

for item in items:
    text = item.text.strip()
    
    if "-" in text:
        parts = text.split("-")
        
        character = parts[0].strip()
        details = parts[1].strip()
        
        #Extracting cause & killer
        cause = None
        killer = None
        
        if "killed by" in details.lower():
            split_details = details.split("killed by")
            cause = split_details[0].strip()
            killer = split_details[1].strip()
        else:
            cause = details
        
        data.append({
            "Character": character,
            "Cause_of_Death": cause,
            "Killer": killer,
            
        })

df = pd.DataFrame(data)

# Name of specie
def get_species(name):
    if "Salvatore" in name:
        return "Vampire"
    elif "Bennett" in name:
        return "Witch"
    elif "Lockwood" in name:
        return "Werewolf"
    elif "Mikaelson" in name:
        return "Original Vampire"
    else:
        return "Human"
df["Species"] = df["Character"].apply(get_species)


#Number of times revived
revived_count_map = {
    "Jeremy Gilbert": 3,
    "Alaric Saltzman": 2,
    "Bonnie Bennett": 2,
    "Elena Gilbert": 1,
    "Tyler Lockwood": 1,
    "Katherine Pierce": 1
}
def get_revived_count(name):
    return revived_count_map.get(name, 0)
df["Revived_Count"] = df["Character"].apply(get_revived_count)

# the timeline when it happened
def get_timeline(text):
    keywords = ["1864", "1800", "century", "years ago", "flashback"]
   
    for word in keywords:
        if word in text.lower():
            return "Flashback"
   
    return "Present"
df["Timeline"] = df["Cause_of_Death"].apply(get_timeline)


#Kill count
kill_count_map = {
    "Stefan Salvatore": 192,
    "Damon Salvatore": 150,
    "Klaus Mikaelson": 300,
    "Elijah Mikaelson": 120,
    "Katherine Pierce": 50,
    "Rebekah Mikaelson": 80,
    "Alaric Saltzman": 25,
    "Bonnie Bennett": 20,
    "Tyler Lockwood": 15,
    "Jeremy Gilbert": 10,
    "Elena Gilbert": 5,
    "Matt Donovan": 1
}
df["Kill_Count"] = df["Character"].apply(lambda x: kill_count_map.get(x, 0))


#Method of death
def get_method(text):
    text = text.lower()
   
    if "stake" in text:
        return "Staked"
    elif "heart" in text:
        return "Heart Extraction"
    elif "burn" in text:
        return "Burned"
    elif "decap" in text:
        return "Decapitated"
    elif "snap" in text:
        return "Neck Snapped"
    elif "Magic" in text:
        return "Magic"
    elif "Natural" in text:
        return "Physical"
        
    else:
        return "None"
df["Method"] = df["Cause_of_Death"].apply(get_method)


df = df.drop_duplicates()
df = df.fillna("Unknown")



df.to_csv("TVD_dataset.csv", index=False)
print("Dataset created!")