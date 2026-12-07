for name, p in [("Primary", PRIMARY_CASE), ("High", HIGH_CASE), ("Low", LOW_CASE)]:
    with xr.open_dataset(p) as ds_tmp:
        mean_f = ((ds_tmp["t"].mean().values - 273.15) * 9.0 / 5.0 + 32.0)
        print(f"{name:8s} -> File: {p.name:22s} | Init: {str(ds_tmp['time'].values)[:16]} | Mean Temp: {mean_f:.1f}°F")

CASES = {"Primary": PRIMARY_CASE,
    "High": HIGH_CASE,
    "Low": LOW_CASE,}

#evaluated @ step 6 so that there is enough precip @ this time
EVAL_STEP = 6

for label, path in CASES.items():
    if not path.exists():
        print(f"{label} missing: {path}")
        continue

    with xr.open_dataset(path) as case:
        frame = case.isel({LEAD_DIM: EVAL_STEP})
        index = calculate_frame_index(frame)

        lat = frame["latitude"].values
        lon = frame["longitude"].values
        init_time = frame["time"].values
        valid_time = frame["valid_time"].values

        print(f"--- {label} Case (F{EVAL_STEP * 6:03d}) ---")
        print(f"Minimum: {np.nanmin(index):.2f} | Maximum: {np.nanmax(index):.2f} | Average: {np.nanmean(index):.2f}\n")

        fig, ax = create_map(
            f"{label} Case — Frost/Ice Cover Impact Index",
            init_time,
            valid_time)
        mesh = ax.pcolormesh(
            lon, lat, index,
            shading="auto", cmap="managua", vmin=0, vmax=100,
            transform=ccrs.PlateCarree())
        fig.colorbar(mesh, ax=ax, label="Index Values (0–100)", location="bottom")
        fig.tight_layout()
        plt.show()

#save images
print("Available forecast lead coordinates:", ds_primary.coords)

for step_idx in range(ds_primary.sizes[LEAD_DIM]):
    frame = ds_primary.isel({LEAD_DIM: step_idx})
    frame_index = calculate_frame_index(frame)

    lead_hr = int(frame[LEAD_DIM].values / np.timedelta64(1, "h"))
    init_time = frame["time"].values
    valid_time = frame["valid_time"].values

    fig, ax = create_map("Frost/Ice Cover Impact Index", init_time, valid_time)
    mesh = ax.pcolormesh(
        frame["longitude"].values,
        frame["latitude"].values,
        frame_index,
        shading="auto", cmap="managua", vmin=0, vmax=100,
        transform=ccrs.PlateCarree())
    
    fig.colorbar(mesh, ax=ax, label="Index Values (0–100)", location="bottom")
    fig.tight_layout()

    out_file = OUTPUT_DIR / f"threat_{lead_hr:03d}.png"
    fig.savefig(out_file, dpi=150, bbox_inches="tight")
    plt.close(fig)

print(f"Saved all {ds_primary.sizes[LEAD_DIM]} maps to {OUTPUT_DIR}")
