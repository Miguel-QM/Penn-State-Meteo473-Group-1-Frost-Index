#plot 6 forecast times
def create_map(title, initialization_time, valid_time, extent=(-125, -66, 24, 50)):
    fig, ax = plt.subplots(figsize=(10, 6), subplot_kw={"projection": ccrs.PlateCarree()})
    ax.set_extent(extent, crs=ccrs.PlateCarree())
    ax.add_feature(cfeature.COASTLINE)
    ax.add_feature(cfeature.BORDERS)
    ax.add_feature(cfeature.STATES)

    ax.set_title(
        f"{title}\nInitialized: {pd.Timestamp(initialization_time):%Y-%m-%d %HZ} | "
        f"Valid: {pd.Timestamp(valid_time):%Y-%m-%d %HZ}")
    return fig, ax


#plotting forecast steps (F000, F012, F024, F036, F048, F060)
lead_index = list((0, 2, 4, 6, 8, 10))
levels_index = np.arange(0, 101, 25)

for ld_idx in lead_index:
    frame = ds_primary.isel({LEAD_DIM: ld_idx})
    frame_index = calculate_frame_index(frame)

    lat = frame["latitude"].values
    lon = frame["longitude"].values
    init_t = frame["time"].values
    valid_t = frame["valid_time"].values

    fig, ax = create_map("Frost/Ice Cover Impact Index", init_t, valid_t)
    mesh = ax.pcolormesh(
        lon, lat, frame_index,
        shading="auto", cmap="managua", vmin=0, vmax=100,
        transform=ccrs.PlateCarree())
    contours = ax.contour(
        lon, lat, frame_index,
        levels=levels_index, colors="white",
        transform=ccrs.PlateCarree())
    ax.clabel(contours, fmt="%d")

    fig.colorbar(mesh, ax=ax, label="Index Values (0–100)", location="bottom")
    fig.tight_layout()
    plt.show()

#look at different variables
peak_frame = ds_primary.isel({LEAD_DIM: 6})
peak_index = calculate_frame_index(peak_frame)

temp_f = (peak_frame["t"].values - 273.15) * 9/5 + 32
dewp_f = (peak_frame["d2m"].values - 273.15) * 9/5 + 32
rh_pct = np.clip(peak_frame["r"].values, 0, 100)
wind_kt = np.hypot(peak_frame["u"].values * 1.94384, peak_frame["v"].values * 1.94384)
ptype_val = peak_frame["ptype"].values

panels = [(temp_f, "Temperature (°F)", "coolwarm", -10, 60),
    (dewp_f, "Dewpoint (°F)", "BrBG", -10, 60),
    (rh_pct, "Relative Humidity (%)", "Blues", 40, 100),
    (wind_kt, "Wind Speed (kt)", "viridis", 0, 40),
    (ptype_val, "Precipitation Type Code", "tab20", 0, 14),
    (peak_index, "Frost/Ice Impact Index (0–100)", "managua", 0, 100),]

fig, axes = plt.subplots(2, 3, figsize=(18, 10), subplot_kw={"projection": ccrs.PlateCarree()})

for ax, (data_arr, label, cmap_name, vmin, vmax) in zip(axes.flat, panels):
    ax.set_extent([-125, -66, 24, 50], crs=ccrs.PlateCarree())
    ax.add_feature(cfeature.COASTLINE, linewidth=0.7)
    ax.add_feature(cfeature.BORDERS, linewidth=0.6)
    ax.add_feature(cfeature.STATES, linewidth=0.5, edgecolor="gray")

    im = ax.pcolormesh(
        peak_frame["longitude"].values,
        peak_frame["latitude"].values,
        data_arr,
        shading="auto", cmap=cmap_name, vmin=vmin, vmax=vmax,
        transform=ccrs.PlateCarree())
    ax.set_title(label, fontsize=11)
    fig.colorbar(im, ax=ax, orientation="horizontal", fraction=0.045, pad=0.05)

valid_str = f"{pd.Timestamp(peak_frame['valid_time'].values):%Y-%m-%d %HZ}"
fig.suptitle(f"Input Fields & Calculated Index — {valid_str}", fontsize=14, fontweight="bold")
fig.tight_layout()
plt.show()

