from pathlib import Path
import csv
import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter

# Define project directories
project_folder = Path(__file__).resolve().parent.parent
figures_folder = project_folder/"figures"
figures_folder.mkdir(exist_ok=True)
results_folder = project_folder/"results"
results_folder.mkdir(exist_ok=True)
summary_file = results_folder/"mask_summary.csv"

# Define reusable figure-saving function
def save_figure(filename):
    plt.tight_layout()
    plt.savefig(
        figures_folder/filename,
        dpi=300,
        bbox_inches="tight"
    )
    plt.close()

# Locate MRI dataset
data_path = project_folder/"data"/"example4d.nii.gz"

if not data_path.is_file():
    data_path = (
        Path(nib.__file__).resolve().parent
        / "tests"
        / "data"
        / "example4d.nii.gz"
    )

if not data_path.is_file():
    raise FileNotFoundError("MRI example dataset could not be found.")
img = nib.load(str(data_path))

# Inspect + standardize MRI orientation
print("\n=== MRI METADATA ===")
print("Original orientation:", nib.aff2axcodes(img.affine))
img= nib.as_closest_canonical(img)

print("Updated orientation:", nib.aff2axcodes(img.affine))

brain = img.get_fdata()
print("4D image shape:", (brain.shape))

volume = brain[:,:,:,0]
print("Selected 3D volume shape:", volume.shape)

print("\nAffine transformation matrix:")
print(np.array2string(img.affine, formatter={'float_kind': lambda x: f'{x:.2e}'}))

# Extract spatial voxel dimensions
voxel_dimensions = img.header.get_zooms()[:3]
dx, dy, dz = voxel_dimensions
print("\nVoxel spacing (mm):", tuple(round(float(x),2) for x in voxel_dimensions))

voxel_volume = np.prod(voxel_dimensions)
print("Individual voxel volume:", round(voxel_volume,2), "mm^3")

nonzero_voxels = volume[volume>0]
total_voxels = volume.size
nonzero_count= nonzero_voxels.size
nonzero_percentage = (nonzero_count/total_voxels)*100

print("\n=== VOXEL INTENSITY STATISTICS ===")
print("Minimum intensity:", np.min(volume))
print("Maximum intensity:", np.max(volume))
print("Mean intensity:", round(np.mean(volume),2))
print("Nonzero mean:", round(np.mean(nonzero_voxels),2))
print("Standard deviation:", round(np.std(volume),2))
print("Total voxels:", total_voxels)
print("Nonzero voxels:", nonzero_count)
print("Nonzero percentage:", round(nonzero_percentage,2), "%")

# Normalize voxel intensities
min_intensity = np.min(volume)
max_intensity = np.max(volume)
if max_intensity == min_intensity:
    raise ValueError("Cannot normalize a constant-intensity volume.")
normalized_volume = (volume - min_intensity) / (max_intensity - min_intensity)

print("\n=== INTENSITY NORMALIZATION ===")
print("Minimum intensity of normalized volume:", np.min(normalized_volume))
print("Maximum intensity of normalized volume:", np.max(normalized_volume))
print("Mean intensity of normalized volume:", round(np.mean(normalized_volume),3))
print("Original shape:", volume.shape)
print("Normalized shape:", normalized_volume.shape)

# Apply Gaussian smoothing
smoothed_volume_1 = gaussian_filter(normalized_volume, sigma=1)
smoothed_volume_3 = gaussian_filter(normalized_volume, sigma=3)

print("\n=== GAUSSIAN SMOOTHING ===")
print("Smoothed volume shape 1:", smoothed_volume_1.shape)
print("Smoothed volume shape 3:", smoothed_volume_3.shape)

print("SD for normalized volume:", round(np.std(normalized_volume),4))
print("SD for smoothed volume 1:", round(np.std(smoothed_volume_1),4))
print("SD for smoothed volume 3:", round(np.std(smoothed_volume_3),4))

# Visualize positive voxel intensity distribution
plt.figure(figsize=(8,5))
plt.hist(nonzero_voxels, bins=50)
plt.xlabel("Voxel intensity")
plt.ylabel("Number of voxels")
plt.title("MRI Intensity Distribution")
save_figure("mri_intensity_histogram.png")

# Calculate middle slice indices
middle_x = volume.shape[0]//2
middle_y = volume.shape[1]//2
middle_z = volume.shape[2]//2

# Visualize orthogonal MRI slices
fig, axes = plt.subplots(1,3, figsize=(12,4))
axes[0].imshow(volume[middle_x,:,:].T,
               cmap="gray",
               origin="lower",
               aspect=dz/dy)
axes[0].set_title("Sagittal")
      
axes[1].imshow(volume[:,middle_y,:].T,
               cmap="gray",
               origin="lower",
               aspect=dz/dx)
axes[1].set_title("Coronal")
      
axes[2].imshow(volume[:,:,middle_z].T,
               cmap="gray",
               origin="lower",
               aspect=dy/dx)
axes[2].set_title("Axial")
save_figure("mri_orthogonal_views.png")
            
fig, axes = plt.subplots(1,2, figsize=(10,5))
axes[0].imshow(volume[:,:,middle_z].T,
               cmap="gray",
               origin="lower",
               aspect=dy/dx
)
axes[0].set_title("Original MRI")

axes[1].imshow(normalized_volume[:,:,middle_z].T,
               cmap="gray",
               origin="lower",
               aspect=dy/dx
)
axes[1].set_title("Normalized MRI")
save_figure("mri_normalization_comparison.png")
            
# Compare Gaussian smoothing strengths
fig, axes = plt.subplots(1,3, figsize=(12,4))
axes[0].imshow(
    normalized_volume[:,:,middle_z].T,
    cmap="gray",
    origin="lower",
    aspect=dy/dx,
    vmin=0,
    vmax=1
)
axes[0].set_title("Normalized MRI")


axes[1].imshow(
    smoothed_volume_1[:,:,middle_z].T,
    cmap="gray",
    origin="lower",
    aspect=dy/dx,
    vmin=0,
    vmax=1
)
axes[1].set_title("Gaussian smoothing @ sigma = 1")


axes[2].imshow(
    smoothed_volume_3[:,:,middle_z].T,
    cmap="gray",
    origin="lower",
    aspect=dy/dx,
    vmin=0,
    vmax=1
)
axes[2].set_title("Gaussian smoothing @ sigma = 3")
save_figure("gaussian_smoothing_comparison.png")
           
# Create and apply foreground intensity mask
foreground_mask = normalized_volume > 0
foreground_voxels = normalized_volume[foreground_mask]

print("\n=== FOREGROUND MASKING ===")
print("Foreground voxel count:", foreground_voxels.size)
print("Mean foreground intensity:", round(np.mean(foreground_voxels),4))
print("Median foreground intensity:", round(np.median(foreground_voxels),4))

# Compare OG to normalized MRI intensities
fig, axes = plt.subplots(1,2, figsize=(10,5))
axes[0].imshow(
    normalized_volume[:,:,middle_z].T,
    cmap="gray",
    origin="lower",
    aspect=dy/dx,
    vmin=0,
    vmax=1
)
axes[0].set_title("Normalized MRI")

axes[1].imshow(
    foreground_mask[:,:,middle_z].T,
    cmap="gray",
    origin="lower",
    aspect=dy/dx,
    vmin=0,
    vmax=1
)
axes[1].set_title("Boolean foreground mask")
save_figure("foreground_mask_comparison.png")

# Apply intensity thresholds
threshold_mask_1 = normalized_volume > 0.2
threshold_mask_2 = normalized_volume > 0.4

fig, axes = plt.subplots(1,3, figsize=(12,4))
axes[0].imshow(
    foreground_mask[:,:,middle_z].T,
    cmap="gray",
    origin="lower",
    aspect=dy/dx,
    vmin=0,
    vmax=1,
)
axes[0].set_title("Original foreground mask")

axes[1].imshow(
    threshold_mask_1[:,:,middle_z].T,
    cmap="gray",
    origin="lower",
    aspect=dy/dx,
    vmin=0,
    vmax=1
)
axes[1].set_title("Threshold > 0.2")

axes[2].imshow(
    threshold_mask_2[:,:,middle_z].T,
    cmap="gray",
    origin="lower",
    aspect=dy/dx,
    vmin=0,
    vmax=1
)
axes[2].set_title("Threshold > 0.4")
save_figure("threshold_mask_comparison.png")
            
# Calculate mask volumes in cubic mm and mL
print("\n=== MASK VOLUME ANALYSIS ===")
masks = [foreground_mask, threshold_mask_1, threshold_mask_2]
mask_labels = ["Original foreground", "Threshold > 0.2", "Threshold > 0.4"]

mask_volumes = []

with open(summary_file, "w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        "mask_label",
        "voxel_count",
        "retention_percentage",
        "volume_mm3",
        "volume_ml"
    ])
    
    for label, mask in zip(mask_labels, masks):
        voxel_count = np.sum(mask)
        retention = (voxel_count / foreground_voxels.size)*100
        volume_mm3 = voxel_count * voxel_volume
        volume_ml = volume_mm3 / 1000
        
        mask_volumes.append(volume_ml)

        writer.writerow([label, voxel_count, round(retention,2), round(volume_mm3,2), round(volume_ml,2)]) 

        print(f"\n{label}")
        print("-"*30)
        print(f"Voxel count: {voxel_count:,}")
        print(f"Foreground retention: {retention:.2f}%")
        print(f"Volume: {volume_ml:.2f} mL")

# Visualize mask volume data
plt.figure(figsize=(8,5))
plt.bar(
    mask_labels,
    mask_volumes,
    width=0.55,
    color=["#f4bdd0", "#e18aaa", "#f06291"]
)
plt.xlabel("Intensity Threshold")
plt.ylabel("Mask volume (mL)")
plt.title("Effect of intensity thresholding on mask volume")
plt.gca().spines["top"].set_visible(False)
plt.gca().spines["right"].set_visible(False)
save_figure("mask_volume_comparison.png")

# Analyses check
print("\n=== ANALYSIS COMPLETE ===")
print("Figures saved to:", figures_folder)
print("Quantitative results saved to:", summary_file)
