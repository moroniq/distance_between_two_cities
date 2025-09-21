\# Distance Between Two Cities



A simple Python program that calculates the geographical distance between two cities in Poland.  

The user provides the names of the cities (and optionally the voivodeship if the name is ambiguous), and the program looks up their coordinates from a CSV file, then computes the distance using the geodesic formula from the `geopy` library.



\## Features

\- Reads a CSV file (`miasta\_z\_wspolrzednimi.csv`) with Polish cities, voivodeships, and their coordinates.

\- Prompts the user to input two city names at runtime.

\- Calculates the distance between the selected cities in kilometers.

\- Handles cases where multiple cities share the same name by allowing filtering by voivodeship.



\## Requirements

\- Python 3.8+

\- Libraries:

&nbsp; - `pandas`

&nbsp; - `geopy`



Install dependencies with:

```bash

pip install pandas geopy





Usage

Clone this repository.



Place the miasta\_z\_wspolrzednimi.csv file (with columns: id, city, voivodeship, latitude, longitude) in the project directory.



Run the script:



python distance.py



When prompted, enter the names of two cities:



Podaj nazwę pierwszego miasta: Bolesławiec

Podaj nazwę drugiego miasta: Bielawa



Output:



Odległość Bolesławiec – Bielawa: 120.45 km

Example of Input File (miasta\_z\_wspolrzednimi.csv)



id,city,voivodeship,latitude,longitude

1,Bolesławiec,Dolnośląskie,51.2630333,15.5651049

2,Nowogrodziec,Dolnośląskie,51.1971363,15.3987046

3,Bielawa,Dolnośląskie,50.6753898,16.6071926





Next Steps / Possible Improvements

-Add fuzzy matching to handle typos in city names.

-Add a GUI or web version.

-Extend the dataset to include cities from other countries.

-Allow the user to select the unit of distance (km, miles, nautical miles).

