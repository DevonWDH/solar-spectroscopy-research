# Solar spectroscopy with a calibrated CMOS spectrograph

**Devon (Dihuan) Wang · UC Berkeley Physics 111B · October 2026**

[Portfolio index](https://github.com/DevonWDH/agentic-ai-portfolio)

This selected experimental physics work sample describes how a tabletop transmission-grating spectrograph was characterized and calibrated, before investigating absorption features in sunlight. My lab partner and I performed the measurements; I used scientific Python and Codex to assist the reduction, figures, and analysis. The aim was to understand what the instrument could actually measure, including when apparently good fits were misleading.

## Experimental workflow

1. Read unsigned 8-bit camera RAW frames (540 × 720 pixels) and convert them to FITS while preserving pixel values. Group dark frames by exposure duration and average five frames pixel by pixel to create each master dark.
2. Estimate detector bias and dark-current slope from the exposure dependence of the master-dark means; use between-frame variation rather than treating hundreds of thousands of correlated pixels as independent observations.
3. Analyze equal-exposure short flat-frame differences to estimate read noise and construct a photon-transfer curve. The long-exposure flats saturated, so they were not used for flat-field division.
4. Select suitable emission-lamp exposures, subtract the corresponding dark frames, reduce image rows to a one-dimensional intensity profile, fit plausible peaks, and compare their assigned wavelengths with NIST reference lines.
5. Fit a wavelength calibration with pixel-position uncertainties, inspect residuals, and use a measured helium emission-line width to estimate spectral resolution.
6. Compare the measured solar spectra at two times with each other and an external BAA solar-spectrum reference, keeping instrumental shifts and response limitations separate from possible atmospheric explanations.

## Detector characterization

![Dark signal versus exposure time](dark-signal.png)

The fitted zero-exposure bias was **0.975 ± 0.018 ADU**; the estimated dark-current slope was **0.0379 ± 0.0018 ADU/s**. Short-exposure flats gave an rms read-noise estimate of **0.742 ± 0.015 ADU**, subject to illumination systematics.

[Photon-transfer diagnostic](photon-transfer.png)

## Wavelength calibration and resolving power

Twelve candidate features from hydrogen, helium, nitrogen and neon lamps were assigned reference wavelengths. The weighted fit gives wavelength = a × pixel + b, with dispersion a = **0.3793 ± 0.0066 nm/pixel** and b = 488.53 ± 3.49 nm.

![Historical wavelength calibration and residuals](wavelength-calibration.png)

A high R² (0.99797) did not imply an adequate uncertainty model: reduced chi-square was **7.69**. The residuals exceed the scale expected from the assigned errors, and the fit does not independently validate all feature assignments. The nitrogen features include a blended line treated as an approximate centroid.

![Historical helium emission-line profile and contributing detector pixels](helium-line-resolution.png)

The selected 706.5195-nm He I line had a full width at half maximum of 5.04 ± 0.10 pixels. Propagating the dispersion and width uncertainties gave a wavelength resolution of approximately **1.912 ± 0.051 nm** and resolving power **R = 369 ± 10**. These are formal estimates; they do not include the full calibration systematic error.

## Solar observations and scientific limitations

Two solar observations shared spectral structure after registration by 15 detector columns, but direct agreement with the BAA reference on the unshifted lamp calibration was weak (Pearson r = 0.114). The available data did not isolate the cause of the shift. Saturated long-exposure flats and unknown wavelength-dependent response prevented a defensible physical solar-temperature inference. Tentative absorption features therefore remained tentative rather than being reported as confirmed detections.

## Reproduce the selected fit

This repository includes [the twelve reduced calibration-feature records](calibration-points.csv) and a portable [Python script](fit_calibration.py) refactored from the original analysis. Run:

```bash
python -m pip install -r requirements.txt
python fit_calibration.py
```

The script repeats the original SciPy ODR calibration, calculates residuals, formal parameter errors, reduced chi-square, and the He I resolving power, then writes a new calibration plot and JSON summary. It uses reduced feature-level measurements, not the raw camera images, so it reproduces calibration and resolution calculations but not the initial extraction or the entire experiment.

The historical plots above are the original analysis outputs. The full submitted lab report, signed checkoff sheets, course-manual reproductions, raw shared images, and external reference spectra are not redistributed here.

## Human–agent collaboration

I used Jupyter notebooks, Python and Codex as research tools. Codex assisted with data-reduction code, figure preparation and converting my report to LaTeX. My lab partner and I inspected outputs against saved measurements, checked equations and assumptions, and made the final scientific judgments. For example, we kept the poor fit agreement and saturation limitations visible rather than using the calibration's high R² to claim successful identification or temperature measurement.

## References and acknowledgments

- UC Berkeley Physics 111B, *SOL Solar Spectroscopy Lab Manual* (August 26, 2026); consulted but not reproduced.
- NIST Physical Measurement Laboratory reference line tables: [hydrogen](https://physics.nist.gov/PhysRefData/Handbook/Tables/hydrogentable2.htm), [helium](https://physics.nist.gov/PhysRefData/Handbook/Tables/heliumtable2.htm), [nitrogen](https://physics.nist.gov/PhysRefData/Handbook/Tables/nitrogentable2.htm), [neon](https://physics.nist.gov/PhysRefData/Handbook/Tables/neontable2.htm).
- R. Leadbeater, BAA Spectroscopy Database, Sun record 9867 (2021), consulted for comparative analysis.
- Thanks to my lab partner and the Physics 111B teaching team for the collaborative experimental work.

**AI disclosure:** OpenAI Codex assisted with implementation, figure generation, technical editing and packaging this portfolio example. No AI output was substituted for measurements or accepted reference wavelengths.
