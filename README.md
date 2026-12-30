# Brain MRI analysis in Python

**how much does an intensity cutoff change the volume of an MRI mask?** i explored this question using the first 3D volume of NiBabel’s [example NIfTI image](https://nipy.org/nibabel/nibabel_images.html). i also compared two strengths of Gaussian smoothing to see which image details became less distinct.

![The same axial slice with three masks. The highest threshold leaves gaps inside the foreground.](figures/threshold_mask_comparison.png)

the white areas show which voxels passed each cutoff. the panels show one middle slice. the measurements below use all 24 slices in the selected volume.

## what changed with the threshold?

| Normalized intensity | Voxels selected | Foreground retained | Mask volume (mL) |
| --- | ---: | ---: | ---: |
| > 0 | 114,862 | 100.00% | 1,010.79 |
| > 0.2 | 100,448 | 87.45% | 883.94 |
| > 0.4 | 59,887 | 52.14% | 527.01 |

raising the cutoff from 0.2 to 0.4 excluded another 40,561 voxels. the 0.4 mask has gaps well inside the original outline as well as changes at the edges. the location of these gaps is one reason to be careful about interpreting the mask. an intensity cutoff alone cannot establish which tissue a voxel represents (requires further segmentation analyses).

![Volumes of the three intensity masks in millilitres](figures/mask_volume_comparison.png)

the bars describe three measurements of the same image. each mask volume equals the number of selected voxels multiplied by the volume of one voxel, divided by 1,000 to convert volume in mm³ to mL. the calculation uses the full spacing values stored in the image header. one voxel occupies approximately 8.8 mm³. the [CSV summary](results/mask_summary.csv) includes both units.

## how smoothing affected the image

![An unsmoothed axial slice and the same slice after two strengths of Gaussian smoothing](figures/gaussian_smoothing_comparison.png)

i applied each [Gaussian filter](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.gaussian_filter.html) separately to the normalized volume. all three panels use the same intensity limits. at σ = 3 voxels, fine boundaries are harder to see. the standard deviation of intensities across the full volume fell from 0.2055 to 0.1992 at σ = 1 and 0.1862 at σ = 3. that measure includes both anatomical variation and background, so its decrease alone cannot tell us how much pure noise was removed.

i used the **unsmoothed** normalized volume for all three masks so i could isolate the effect of changing the cutoff.

## reading the scan

- **Dimensions.** the file contains two 3D volumes. the script selects the first, with 128 × 96 × 24 voxels. spatial spacing is approximately 2 × 2 × 2.2 mm. only the first three header spacings enter the volume calculation.
- **Orientation.** NiBabel [reorders or flips voxel axes](https://nipy.org/nibabel/image_orientation.html) from LAS to the closest RAS orientation. the plotted axial view has anterior at the top and the subject’s right on the right side of the screen. the slice planes are approximate because the acquisition grid is tilted. no resampling is performed. the short extent along the third axis explains the narrow side views.
- **Intensity.** min-max normalization maps the sampled range of 0–1,162 to 0–1. the original and normalized panels retain the same relative contrast. Matplotlib automatically scales each panel to its own range, which explains why the two slices look alike.
- **Foreground.** in this example the minimum is zero. a mask of normalized intensities above zero therefore identifies the original positive voxels.tThe foreground mean is 0.3821 and its median is 0.4045.

[Three views](figures/mri_orthogonal_views.png) · [Original intensity histogram](figures/mri_intensity_histogram.png) · [Normalization](figures/mri_normalization_comparison.png) · [Foreground mask](figures/foreground_mask_comparison.png)

## reproduce the analysis

i used Python 3.12; from the repository root, run the following commands in a terminal.

```bash
python3 -m pip install -r requirements.txt
python3 src/analyze_mri.py
```

on a Mac with IDLE, install the dependencies in the Python environment that runs IDLE. open [analyze_mri.py](src/analyze_mri.py) and choose **Run → Run Module**. the script saves seven PNGs in `figures/` and a table in `results/` without opening plot windows (helps with large-file freezing). rerunning replaces those outputs.

### windows

open PowerShell or Command Prompt in the repository's root folder and run:

```bash
py -m pip install -r requirements.txt
py src/analyze_mri.py
```

if `py` is unavailable, try replacing it with `python`.

the script uses a local `data/example4d.nii.gz` if present. otherwise it reads the example distributed with the pinned NiBabel package. this repository contains no raw scan. to check a fresh run, look for 294,912 total voxels and compare the generated table with the three rows above.

tested with Python 3.12, NiBabel 5.5.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8.

## scope + academic integrity

this is an educational analysis of one example MRI volume. the thresholds were selected to illustrate and test sensitivity to the choice of cutoff. the masks have no reference tissue labels, so the analysis cannot measure segmentation accuracy, identify lesions or estimate total anatomical brain volume! the project is set to use openly available structural MRI datasets, selected w/ consideration for licensing, privacy, and reproducibility. no private patient data or unpublished data will be used. this is an independent educational project, not a clinical/diagnostic tool!
