# import ROOT

# PDF_FILENAME = "DeltaTV_fits.pdf"

# input_file = ROOT.TFile.Open("DeltaTV_Inner6MVN.root")
# histogram_2d = input_file.Get("h2")

# canvases = {}
# projections = {}

# for detector_number in range(1, 32):
#     x_bin = histogram_2d.GetXaxis().FindBin(detector_number)
#     projection = histogram_2d.ProjectionY("proj_%d" % detector_number, x_bin, x_bin)
#     projection.SetTitle("MVN %d" % detector_number)
#     projection.GetXaxis().SetTitle("DeltaTV")

#     canvas = ROOT.TCanvas("canvas_%d" % detector_number,
#                           "DeltaTV MVN %d" % detector_number, 800, 600)
#     projection.Draw("hist")
#     canvas.Update()

#     if detector_number == 1:
#         canvas.Print(PDF_FILENAME + "[")

#     canvas.Print(PDF_FILENAME)

#     canvases[detector_number] = canvas
#     projections[detector_number] = projection

# canvas.Print(PDF_FILENAME + "]")
# input("Press Enter to close all canvases")

#THE CODE EXTRACTS THE PROJECTION PER DETECTOR FOR TIME/ EASIER THAN MAKING 32 HISTS. CHECKED AND GIVES SAME RESULT

import ROOT

SECONDARY_AMPLITUDE_RATIO = 0.053
SECONDARY_MEAN_OFFSET = -960.0
SECONDARY_SIGMA = 276.0

INITIAL_SIGMA = 318.0
FIT_RANGE_BELOW_PEAK = 1800.0
FIT_RANGE_ABOVE_PEAK = 1200.0

PEAK_SEARCH_SIGMA_BINS = 20.0
PEAK_SEARCH_THRESHOLD = 0.10

PDF_FILENAME = "DeltaTV_fits_energy_thresh_100.pdf"
OUTPUT_TEXT_FILENAME = "DeltaTV_mean_per_crystal_energy_thresh_100.txt"
output_text_file = open(OUTPUT_TEXT_FILENAME, "w")

input_file = ROOT.TFile.Open("DeltaTV_ExogamMVN_energy_thresh_100.root")
histogram_2d = input_file.Get("h2")

fit_formula = ("[0]*TMath::Gaus(x,[1],[2])"
               " + %g*[0]*TMath::Gaus(x,[1]+(%g),%g)"
               " + [3] + [4]*x") % (SECONDARY_AMPLITUDE_RATIO,
                                    SECONDARY_MEAN_OFFSET,
                                    SECONDARY_SIGMA)

canvases = {}
projections = {}
fit_functions = {}
fitted_means = {}

for detector_number in range(1, 32):
    x_bin = histogram_2d.GetXaxis().FindBin(detector_number)
    projection = histogram_2d.ProjectionY("proj_%d" % detector_number, x_bin, x_bin)
    projection.SetTitle("MVN %d" % detector_number)
    projection.GetXaxis().SetTitle("DeltaTV")

    if projection.Integral() == 0:
        print("%2d  empty" % detector_number)
        continue

    spectrum = ROOT.TSpectrum()
    number_found = spectrum.Search(projection, PEAK_SEARCH_SIGMA_BINS,
                                   "nodraw", PEAK_SEARCH_THRESHOLD)
    if number_found == 0:
        print("%2d  no peak found" % detector_number)
        continue

    peak_positions = spectrum.GetPositionX()
    peak_heights = spectrum.GetPositionY()
    tallest_index = max(range(number_found), key=lambda index: peak_heights[index])
    main_peak_position = peak_positions[tallest_index]
    main_peak_height = peak_heights[tallest_index]

    fit_low = main_peak_position - FIT_RANGE_BELOW_PEAK
    fit_high = main_peak_position + FIT_RANGE_ABOVE_PEAK

    fit_function = ROOT.TF1("fit_%d" % detector_number, fit_formula, fit_low, fit_high)
    fit_function.SetParameter(0, main_peak_height)
    fit_function.SetParameter(1, main_peak_position)
    fit_function.SetParameter(2, INITIAL_SIGMA)
    fit_function.SetParameter(3, 0.0)
    fit_function.SetParameter(4, 0.0)
    fit_function.SetParName(0, "amplitude")
    fit_function.SetParName(1, "mean")
    fit_function.SetParName(2, "sigma")
    fit_function.SetParName(3, "background_constant")
    fit_function.SetParName(4, "background_slope")
    fit_function.SetLineColor(ROOT.kRed)

    projection.Fit(fit_function, "RQ")

    fitted_mean = fit_function.GetParameter(1)
    fitted_mean_error = fit_function.GetParError(1)
    fitted_sigma = fit_function.GetParameter(2)
    degrees_of_freedom = fit_function.GetNDF()
    reduced_chi_square = (fit_function.GetChisquare() / degrees_of_freedom
                          if degrees_of_freedom > 0 else 0.0)

    fitted_means[detector_number] = (fitted_mean, fitted_mean_error)

    print("%2d  mean = %9.2f" % (detector_number, fitted_mean))
    output_text_file.write("%d %.2f\n" % (detector_number, fitted_mean))

    canvas = ROOT.TCanvas("canvas_%d" % detector_number,
                          "DeltaTV MVN %d" % detector_number, 800, 600)
    projection.Draw("hist")
    fit_function.Draw("same")
    canvas.Update()

    if detector_number == 1:
        canvas.Print(PDF_FILENAME + "[")

    canvas.Print(PDF_FILENAME)

    canvases[detector_number] = canvas
    projections[detector_number] = projection
    fit_functions[detector_number] = fit_function

canvas.Print(PDF_FILENAME + "]")
output_text_file.close()

input("Press Enter to close all canvases")
