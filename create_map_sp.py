# Import necessary libraries
from geobr import read_municipality
import geopandas as gpd
import pandas as pd
import unicodedata
import os

# --- Data Loading ---

print("Loading municipality data for São Paulo and Paraná...")
try:
    sp_munis = read_municipality(code_muni=35, year=2020)
    pr_munis = read_municipality(code_muni=41, year=2020)
    
    all_munis = pd.concat([sp_munis, pr_munis], ignore_index=True)
    print("Data loaded successfully.")
except Exception as e:
    print(f"Error loading data from geobr: {e}")
    exit()

# --- City Group Def
city_groups = {
    "SANTA_CRUZ": [
        "Barra Do Jacare", "Cambara", "Canitar", "Chavantes",
        "Jacarezinho", "Ourinhos", "Ribeirao Claro", "Sao Pedro do Turvo",
        "Ubirajara"
    ],
    "PIRATININGA": [
        "Aluminio", "Aracariguama", "Aracoiaba Da Serra", "Capela Do Alto",
        "Ibiuna", "Ipero", "Mairinque", "Salto De Pirapora", "Sao Roque",
        "Sorocaba", "Votorantim"
    ],
    "PAULISTA": [
        "BARRINHA", "DUMONT", "GUATAPARA", "LUIS ANTONIO", "PONTAL",
        "PRADOPOLIS", "SERTAOZINHO"
    ]
}

# --- Normalization Function ---
def normalize(s):
    # is a string
    if not isinstance(s, str):
        return ""
    #  uppercase first
    s_upper = s.upper()
    #  remove accents
    nfkd_form = unicodedata.normalize('NFKD', s_upper)
    # only ASCII 
    return "".join([c for c in nfkd_form if not unicodedata.combining(c)])

# --- Data Processing and File Export ---

print("Normalizing municipality names...")
all_munis['name_clean'] = all_munis['name_muni'].apply(normalize)
print("Normalization complete.")


output_dir = "city_maps"
if not os.path.exists(output_dir):
    os.makedirs(output_dir)
    print(f"Created directory: {output_dir}")

# Loop through each defined city group
for group_name, cities in city_groups.items():
    print(f"\nProcessing group: {group_name}...")

    # Normalize the list of city names for the current group
    cities_clean = [normalize(c) for c in cities]

    # Filter the main dataframe to select only the municipalities in the current group
    selected = all_munis[all_munis['name_clean'].isin(cities_clean)]

    # Check if any cities were found for the group
    if not selected.empty:
        # Define the output filename
        output_filename = os.path.join(output_dir, f"{group_name}.json")
        
        # Save the filtered data to a GeoJSON file
        try:
            selected.to_file(output_filename, driver="GeoJSON")
            print(f"Successfully saved {len(selected)} municipalities to: {output_filename}")
        except Exception as e:
            print(f"Error saving file for group {group_name}: {e}")
    else:
        # Inform the user if no matching municipalities were found
        print(f"Warning: No matching municipalities found for the group '{group_name}'.")
        # You can uncomment the line below to debug which cities were not found
    found_cities = all_munis[all_munis['name_clean'].isin(cities_clean)]['name_clean'].tolist()
    not_found = [city for city in cities_clean if city not in found_cities]
    print(f"Could not find: {not_found}")

print("\nAll processing complete.")
