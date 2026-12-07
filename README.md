# Penn State Meteo473 Group 1 Frost Index
**Audience/Purpose:** Intended audience for this index is users that anticipate winter precipitation or the possibility of winter precipitation impacting their vehicle. This would mostly be tailored to northern U.S. regions and would be utilized in winter months where frost could appear when there isn't necessarily only winter precipitation possible. Audience is intended to utilize this index to see if there is the need to account for time to scrape/brush off a windshield before heading to their vehicles

**Index Categories:** For the Frost Index scale, a 0 identifies conditions that are too warm for frost or ice development on a windshield. 1-35 identify that there is a low threat of this ice or frost development. This low threat is because below-freezing temperatures are present, but that the air is dry or wind is too strong for accumulation. This would just mean that patchy frost is possible. 36-70 display a moderate threat of ice or frost development, as cold, calm, and humid conditions are present. There could be morning frost or snow during this threshold. Lastly, 71-100 identify that there is a high threat of frost or ice development. There are below-freezing temperatures, or winter precipitation present that will ensure that there is something on the windshield that needs to be tended to.

**Update Time:** 10AM on Monday, November 30th

**Limitations:** Limitations to the index are time of day, as solar radiation could impact temperatures and change the index presentation, as well as time of year. This index will not be easily utilized in summer months, as temperatures will not be low enough to be part of any of the index categories. Additionally, precipitation rates are not accounted for, so the index will not reflect a difference between weather events such as light flurries vs. heavier snowfall. This might limit the audience's preference for using the index.

**Execution Instructions:** The python scripts provided are separated for user ease by dividing each milestone notebook into 3 parts. MS1 scripts (in order of completion) are: "Data_Check," "Creating_a_Case," and "Investigate_ForecastTime." MS2 scripts (in order of completion) are: "Creating_Cases_initialize_Index," "Plotting_Cases," and "Plot_Timesteps." These python files are code files that can be copied and pasted for utilization with your specific model or timestep. They are separated as so to hopefully allow the user to see the different steps and correct mistakes if they are made within certain sections, rather than locating where a mistake is within a long script with all of the necessary steps.

**Anna's Contribution:** Wrote the ReadMe file description and converted code from the milestones into separate files and uploaded them. 

**Miguel's Contribution:** 

**Dan's Contribution:** 

**Formulas:**

Formulas for Math Conversions:

        temp_f = (peak_frame["t"].values - 273.15) * 9/5 + 32

        dewp_f = (peak_frame["d2m"].values - 273.15) * 9/5 + 32

        rh_pct = np.clip(peak_frame["r"].values, 0, 100)

        wind_kt = np.hypot(peak_frame["u"].values * 1.94384, peak_frame["v"].values * 1.94384)

        ptype_val = peak_frame["ptype"].values


Formulas for Index Weights:

        index = 100 * (
 
        0.30 * temp_contribution +
        
        0.15 * rh_contribution +
        
        0.15 * dew_contribution +
        
        0.25 * precip_contribution +
        
        0.15 * wind_contribution )

**Example Image of Index Results:**
<img width="1484" height="886" alt="threat_132" src="https://github.com/user-attachments/assets/3fdd468a-1c89-40fa-9e86-f99281268e65" />

