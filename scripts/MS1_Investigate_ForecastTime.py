print(ds.dims)
# Example if your forecast lead dimension is "step":
# frame = ds.isel(step=6)
# print(list(frame.data_vars))
# TODO: create and interpret maps for at least four selected inputs.

import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import numpy as np
import xarray as xr
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap


#create_map tool
def create_map(title, initialization_time, valid_time, extent=(-125, -66, 24, 50)):
    fig, ax = plt.subplots(figsize=(10, 6), subplot_kw={"projection": ccrs.PlateCarree()})
    ax.set_extent(extent, crs=ccrs.PlateCarree())
    ax.add_feature(cfeature.COASTLINE)
    ax.add_feature(cfeature.BORDERS)
    ax.add_feature(cfeature.STATES)
    
    # map for forecast hr
    change_in_time = pd.Timestamp(valid_time) - pd.Timestamp(initialization_time)
    seconds_to_hrs = int(change_in_time.total_seconds() / 3600)
    
    ax.set_title(
        f"{title}\nInitialized: {pd.Timestamp(initialization_time):%Y-%m-%d %HZ} | "
        f"Valid: {pd.Timestamp(valid_time):%Y-%m-%d %HZ}")
    return fig, ax

#open data for timestep
ds = xr.open_dataset(FINAL_FILE)

#first index
ds_step = ds.isel(step=1)

#1-D coordinates
lon = ds_step["longitude"].values
lat = ds_step["latitude"].values

#time values
init_time = ds_step["time"].values
valid_time = ds_step["valid_time"].values

# Map 1 - Temperature


#Kelvin to F
t_fahrenheit = (ds_step["t"].values - 273.15) * 9/5 + 32

fig, ax = create_map("1000 hPa Temperatures", init_time, valid_time)
levels_t = np.arange(10, 95, 5)

mesh = ax.pcolormesh(lon, lat, t_fahrenheit, shading="auto", cmap="coolwarm", transform=ccrs.PlateCarree())
contours = ax.contour(lon, lat, t_fahrenheit, levels=levels_t, colors="black", transform=ccrs.PlateCarree())
ax.clabel(contours, fmt="%d")

fig.colorbar(mesh, ax=ax, label="Temperature (°F)")
fig.tight_layout()
plt.show()

# Map 2 - Dew Point

#Dewpt Kelvin to F
td_fahrenheit = (ds_step["d2m"].values - 273.15) * 9/5 + 32

fig, ax = create_map("1000 hPa Dewpoint Temperature Field", init_time, valid_time)
levels_td = np.arange(0, 80, 4)

mesh = ax.pcolormesh(lon, lat, td_fahrenheit, shading="auto", cmap="GnBu", transform=ccrs.PlateCarree())
contours = ax.contour(lon, lat, td_fahrenheit, levels=levels_td, colors="black", transform=ccrs.PlateCarree())
ax.clabel(contours, fmt="%d")

fig.colorbar(mesh, ax=ax, label="Dewpoint (°F)")
plt.show()

# Map 3 - Relative Humidity

relative_humidity = ds_step["r"].values

#values between 0% and 100% just in case
relative_humidity = np.clip(relative_humidity, 0, 100)

#custom RH colormap 
rh_colors = ["red", "gainsboro", "blue"]
my_rh_cmap = LinearSegmentedColormap.from_list("Simple_RH", rh_colors)

#Plot Relative Humidity Map
fig, ax = create_map("1000 hPa Relative Humidity Field", init_time, valid_time)
levels_rh = np.arange(10, 101, 10)

#singular lon, lat coordinates
mesh_rh = ax.pcolormesh(lon, lat, relative_humidity, shading="auto", cmap="RdPu", transform=ccrs.PlateCarree(), vmin=0, vmax=100)
contours_rh = ax.contour(lon, lat, relative_humidity, levels=levels_rh, colors="black", linewidths=0.5, transform=ccrs.PlateCarree())
ax.clabel(contours_rh, fmt="%d")

fig.colorbar(mesh_rh, ax=ax, label="Relative Humidity (%)")
fig.tight_layout()
plt.show()

# Map 4 - Precip Rate

#kg/m^2/s t0 mm/hr
precip_rate = ds_step["tprate"].values * 3600

fig, ax = create_map("Surface Total Precipitation Rate", init_time, valid_time)
precip_levels = [0.1, 1, 2, 5, 10, 15, 25, 50]

mesh = ax.pcolormesh(lon, lat, precip_rate, shading="auto", cmap="turbo", transform=ccrs.PlateCarree(), vmin=0.1)
contours = ax.contour(lon, lat, precip_rate, levels=precip_levels, colors="black", transform=ccrs.PlateCarree())
ax.clabel(contours, fmt="%.1f")

fig.colorbar(mesh, ax=ax, label="Precipitation Rate (mm/hr)")
fig.tight_layout()
plt.show()

#Custom Colormap

#m/s to knots
u_knots = ds_step["u"].values * 1.94384
v_knots = ds_step["v"].values * 1.94384

#pythagoreum theorum for total wind
wind_squared = (u_knots ** 2) + (v_knots ** 2)
derived_wind_speed = wind_squared ** 0.5

#custom color map
simple_wind_colors = ["pink", "purple", "lightblue", "blue", "green"]
my_wind_cmap = LinearSegmentedColormap.from_list("Wind_Hazard", simple_wind_colors)

#map
fig, ax = create_map("1000 hPa Derived Wind Speed", init_time, valid_time)
levels_wspd = np.arange(0, 55, 5)

#plot
mesh_wind = ax.pcolormesh(lon, lat, derived_wind_speed, shading="auto", cmap=my_wind_cmap, transform=ccrs.PlateCarree(), vmin=0, vmax=50)

#wind barbs every 15 points so they match and are not too much -> above contours so that it looks nicer
ax.barbs(lon[::15], lat[::15], u_knots[::15, ::15], v_knots[::15, ::15], transform=ccrs.PlateCarree(), color="red")

contours_wind = ax.contour(lon, lat, derived_wind_speed, levels=levels_wspd, colors="black", transform=ccrs.PlateCarree())
ax.clabel(contours_wind, fmt="%d")


#finishing touches
fig.colorbar(mesh_wind, ax=ax, label="Wind Speed (knots)")
fig.tight_layout()
plt.show()

#Place Observations into Observations folder
OBS_DIR = Path("observations/")
OBS_DIR.mkdir(exist_ok=True)