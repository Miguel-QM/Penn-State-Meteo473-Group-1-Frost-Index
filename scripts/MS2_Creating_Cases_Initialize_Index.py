from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature

#create cases
DATA_DIR = Path("data")
OUTPUT_DIR = Path("website/images")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PRIMARY_CASE = DATA_DIR / "primary_event.nc"
HIGH_CASE = DATA_DIR / "high_event_fixed.nc"
LOW_CASE = DATA_DIR / "low_event.nc"

LEAD_DIM = "step"

if PRIMARY_CASE.is_file():
    ds_primary = xr.open_dataset(PRIMARY_CASE)
    print("Dataset dimensions:", ds_primary.sizes)
    print("Available variables:", list(ds_primary.data_vars))
else:
    print("Missing file:", PRIMARY_CASE)

#normalize the inputs for the index
def normalize_inputs(ds_step):
    """Converts units and returns normalized (0-1) contribution arrays for one timestep."""
    #conversions
    temp_f = (ds_step["t"].values - 273.15) * 9/5 + 32
    td_f = (ds_step["d2m"].values - 273.15) * 9/5 + 32
    rh = np.clip(ds_step["r"].values, 0, 100)

    u_kt = ds_step["u"].values * 1.94384
    v_kt = ds_step["v"].values * 1.94384
    wind_kt = np.hypot(u_kt, v_kt)

    #temperature
    temp_cont = np.zeros_like(temp_f, dtype=float)
    temp_cont[temp_f < 0] = 1.0
    m_cold = (temp_f >= 0) & (temp_f < 32)
    temp_cont[m_cold] = 1.0 - (temp_f[m_cold] * 0.0125)
    m_marg = (temp_f >= 32) & (temp_f < 36)
    temp_cont[m_marg] = (temp_f[m_marg] * -0.125) + 4.6

    #rh
    rh_cont = np.zeros_like(temp_f, dtype=float)
    rh_cont[rh >= 95] = 1.0 #95 will be 95% and just set to 100%

    #dewpt depression
    depression = np.maximum(temp_f - td_f, 0)
    dew_cont = np.zeros_like(temp_f, dtype=float)
    dew_cont[depression <= 1.0] = 1.0

    #ptype
    frozen_codes = list((3, 4, 5, 6, 7, 8, 9, 12))
    frozen_mask = np.isin(ds_step["ptype"].values, frozen_codes)
    precip_cont = np.zeros_like(temp_f, dtype=float)
    precip_cont[frozen_mask] = 1.0

    #wind
    wind_cont = np.zeros_like(temp_f, dtype=float)
    wind_cont[wind_kt <= 5] = 1.0
    m_wind = (wind_kt > 5) & (wind_kt < 30)
    wind_cont[m_wind] = (30 - wind_kt[m_wind]) / 25.0

    return temp_cont, rh_cont, dew_cont, precip_cont, wind_cont

#weighted contributions
#2by2 grid arrays
t_cont = np.array([[0.8, 1.0], [0.4, 0.6]])
rh_cont = np.array([[0.9, 1.0], [0.2, 0.5]])
d_cont = np.array([[0.6, 0.7], [0.4, 0.9]])
p_cont = np.array([[1.0, 1.0], [0.0, 0.0]])
w_cont = np.array([[0.8, 0.4], [0.8, 0.2]])

demo_index = (
    0.30 * t_cont +
    0.15 * rh_cont +
    0.15 * d_cont +
    0.25 * p_cont +
    0.15 * w_cont) * 100

#check
print("frost/ice index:")
print(demo_index)
print()

#check shapes
print("input shape:", t_cont.shape)
print("output shape:", demo_index.shape)

#index weights
def calculate_index(temp_contribution, rh_contribution, dew_contribution, precip_contribution, wind_contribution):
    #this will take 0-1 arrays and return a 0-100 threat index
    
    index = 100 * (
        0.30 * temp_contribution +
        0.15 * rh_contribution +
        0.15 * dew_contribution +
        0.25 * precip_contribution +
        0.15 * wind_contribution)
    
    #overall threat if temperature is 0 (>= 36°F)
    index[temp_contribution == 0] = 0
    return index


def calculate_frame_index(ds_step):
    #threat index for single step
    t_c, rh_c, d_c, p_c, w_c = normalize_inputs(ds_step)
    return calculate_index(t_c, rh_c, d_c, p_c, w_c)

#check index
INPUT_NAMES = ["t", "d2m", "tcc", "tprate", "ptype", "r", "u", "v"]

frame = ds_primary.isel({LEAD_DIM: 6})  # Peak forecast step (F036)
arrays = [frame[name].values for name in INPUT_NAMES]
index = calculate_frame_index(frame)

print("Variable Names:", INPUT_NAMES)
print()
print("Simple Checks:")
for idx, arr in enumerate(arrays):
    print(f"Input shape (Array Variable {idx + 1}): {arr.shape}")

print()
print("Index's Output Shape:", index.shape)
print()
print("Index Minimum:", np.nanmin(index))
print("Index Maximum:", np.nanmax(index))