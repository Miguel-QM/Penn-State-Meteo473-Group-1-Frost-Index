# Penn State Meteo473 Group 1 Frost Index

### Audience/Purpose:
Intended audience for this index is users that anticipate winter precipitation or the possibility of winter precipitation impacting their vehicle. This would mostly be tailored to northern U.S. regions and would be utilized in winter months where frost could appear when there isn't necessarily only winter precipitation possible. Audience is intended to utilize this index to see if there is the need to account for time to scrape/brush off a windshield before heading to their vehicles

### Index Categories:
For the Frost Index scale, a 0 identifies conditions that are too warm for frost or ice development on a windshield. 

1-35 identify that there is a low threat of this ice or frost development. This low threat is because below-freezing temperatures are present, but that the air is dry or wind is too strong for accumulation. This would just mean that patchy frost is possible. 

36-70 display a moderate threat of ice or frost development, as cold, calm, and humid conditions are present. There could be morning frost or snow during this threshold. 

Lastly, 71-100 identify that there is a high threat of frost or ice development. There are below-freezing temperatures, or winter precipitation present that will ensure that there is something on the windshield that needs to be tended to.

| Index Range | Threat Level | Atmospheric Conditions | Expected Windshield Impact |
| :---: | :--- | :--- | :--- |
| **0** | **None** | Temperatures are too warm for frost or ice development. | No scraping or brushing needed. |
| **1–35** | **Low Threat** | Below-freezing temperatures are present, but the air is dry or winds are too strong for major accumulation. | Patchy frost is possible. |
| **36–70** | **Moderate Threat** | Cold, calm, and humid conditions are present. | Morning frost or light snow buildup is possible. |
| **71–100** | **High Threat** | Below-freezing temperatures and/or winter precipitation are present. | Frost, snow, or ice will be on the windshield and need to be cleared before driving. |

### Update Time:
12AM on Wednesday, December 9th

### Limitations:
Limitations to the index are time of day, as solar radiation could impact temperatures and change the index presentation, as well as time of year. This index will not be easily utilized in summer months, as temperatures will not be low enough to be part of any of the index categories. Additionally, precipitation rates are not accounted for, so the index will not reflect a difference between weather events such as light flurries vs. heavier snowfall. This might limit the audience's preference for using the index.

### Execution Instructions: 
The python scripts provided are separated for user ease by dividing each milestone notebook into 3 parts.

MS1 scripts (in order of completion) are: "Data_Check," "Creating_a_Case," and "Investigate_ForecastTime." MS2 scripts (in order of completion) are: "Creating_Cases_initialize_Index," "Plotting_Cases," and "Plot_Timesteps." 

These python files are code files that can be copied and pasted for utilization with your specific model or timestep. They are separated as so to hopefully allow the user to see the different steps and correct mistakes if they are made within certain sections, rather than locating where a mistake is within a long script with all of the necessary steps.

### Model & Data Source:
ECMWF 00Z run, January 24, 2026 – March 3, 2026, 0–240h at 6h intervals

**Variables Used from ECMWF:**

| Variable | Description | Raw Units | Converted Units |
| :--- | :--- | :--- | :--- |
| `t` | Air Temperature | Kelvin (`K`) | Fahrenheit (`°F`) |
| `d2m` | 2m Dew Point Temperature | Kelvin (`K`) | Fahrenheit (`°F`) |
| `r` | Relative Humidity | Percent (`%`) | Percent (`%`) |
| `u` | Wind U-Component (east–west speed) | `m/s` | Combined into Knots (`kt`) |
| `v` | Wind V-Component (north–south speed) | `m/s` | Combined into Knots (`kt`) |
| `ptype` | Precipitation Type | WMO Code | Dimensionless Weight |

**Precipitation Type Codes (`ptype`):**

| Code | Precipitation Type | Code | Precipitation Type |
| :---: | :--- | :---: | :--- |
| **0** | No Precipitation | **7** | Mixture of Rain and Snow |
| **1** | Rain | **8** | Ice Pellets (Sleet) |
| **2** | Thunderstorm | **9** | Graupel |
| **3** | Freezing Rain | **10** | Hail |
| **4** | Mixed / Ice | **11** | Drizzle |
| **5** | Snow | **12** | Freezing Drizzle |
| **6** | Wet Snow | **255** | Missing |

### Sub-Index Normalization (0 to 1 Scale)
Before multiplying by the weights above, each variable is scaled between 0 and 1 so that 0 means conditions are too warm, dry, or windy for frost, and 1 means conditions are ideal for frost or ice buildup on a windshield:

* **Temperature (`temp_contribution`, 30% weight):** Anything above 36 °F is set to 0 since it is too warm for frost. Between 36 °F and 32 °F, the score scales from 0.1 to 0.6. Between 32 °F and 0 °F, it scales from 0.6 to 1, and anything at or below 0 °F gets a full 1.
* **Dewpoint (`dew_contribution`, 15% weight):** Uses the dewpoint depression (temperature minus dewpoint). When dewpoint equals temperature (0 °F spread), the air is saturated and gets a 1. Any spread greater than 0 °F gets a 0.
* **Relative Humidity (`rh_contribution`, 15% weight):** Sets 100% relative humidity to 1 since full saturation is needed for frost, while anything at 99% or below gets a 0.
* **Precipitation Type (`precip_contribution`, 25% weight):** Based on the ECMWF `ptype` codes. Snow gets 1, sleet (ice pellets) scales between 0.8 and 1, freezing rain scales between 0.7 and 0.9, and plain rain gets 0.
* **Wind Speed (`wind_contribution`, 15% weight):** Calm winds help frost form, while strong winds mix warmer air downward and prevent it. Winds at or below 5 kt get a 1, scaling down from 1 to 0 between 5 kt and 30 kt, and anything at or above 30 kt gets a 0.

### Team Contributions:
* **Anna Ruhl:** Wrote the ReadMe file description and converted code from the milestones into separate files. Also formatted the AI disclosure form and the gitignore.
* **Miguel :** Created the GitHub repository. Added in the MS1 and MS2 notebooks under the notebooks section. Created the "docs", "notebooks", and "scripts" folders for team members to fill. Also added in the LICENSE section of the repository. Added the group website URL under the "About" section.
* **Dan :** Edited converted code and uploaded to GitHub. 

### Formulas:

**Formulas for Math Conversions:**

        temp_f = (peak_frame["t"].values - 273.15) * 9/5 + 32

        dewp_f = (peak_frame["d2m"].values - 273.15) * 9/5 + 32

        rh_pct = np.clip(peak_frame["r"].values, 0, 100)

        wind_kt = np.hypot(peak_frame["u"].values * 1.94384, peak_frame["v"].values * 1.94384)

        ptype_val = peak_frame["ptype"].values


**Formulas for Index Weights:**

        index = 100 * (
 
        0.30 * temp_contribution +
        
        0.15 * rh_contribution +
        
        0.15 * dew_contribution +
        
        0.25 * precip_contribution +
        
        0.15 * wind_contribution )

### Example Image of Index Results:
<img width="1484" height="886" alt="threat_132" src="https://github.com/user-attachments/assets/3fdd468a-1c89-40fa-9e86-f99281268e65" />

