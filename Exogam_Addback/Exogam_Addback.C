#define Exogam_Addback_cxx

#include "Exogam_Addback.h"
#include <TCanvas.h>
#include <TFile.h>
#include <fstream>

void Exogam_Addback::Begin(TTree * /*tree*/)
{
}

void Exogam_Addback::SlaveBegin(TTree * /*tree*/)
{
   std::ifstream calibration_file("/media/olivia/Partition1/Exogam/Exogam_Addback/Inner6MV_calibration.txt");
   int detector_number = 0;
   double slope = 0.0;
   double intercept = 0.0;
   while (calibration_file >> detector_number >> slope >> intercept) {
      calibration_slope[detector_number] = slope;
      calibration_intercept[detector_number] = intercept;
   }
   calibration_file.close();

   std::ifstream time_file("/media/olivia/Partition1/Exogam/Exogam_Addback/DeltaTV_mean_per_crystal_energy_thresh_100.txt");
   double detector_mean = 0.0;
   while (time_file >> detector_number >> detector_mean) {
      //calibration relative to a detector 
      time_shift_by_detector[detector_number] = detector_mean - 31490.31;
   }
   time_file.close();

   histogram_addback = new TH1F("histogram_addback", "Inner6MV addback;energy (keV);counts", 10080, 60, 6000);
   fOutput->Add(histogram_addback);

  // histogram_no_addback = new TH1F("histogram_no_addback", "Inner6MV no addback;energy (keV);counts", 10080, 60, 6000);
  // fOutput->Add(histogram_no_addback);
}

bool Exogam_Addback::Process(Long64_t entry)
{
   fReader.SetLocalEntry(entry);

   int multiplicity = *Inner6MVM;

   int highest_hit = -1;
   double highest_energy = 0.0;
   for (int hit = 0; hit < multiplicity; hit++) {
      if (Inner6MV[hit] <= 150) continue;

      double aligned_time = DeltaTV[hit] - time_shift_by_detector[Inner6MVN[hit]];
    //  if (aligned_time < 30900 || aligned_time > 32200) continue;

      double energy = calibration_slope[Inner6MVN[hit]] * Inner6MV[hit] + calibration_intercept[Inner6MVN[hit]];
      //histogram_no_addback->Fill(energy);

      if (highest_hit == -1 || energy > highest_energy) {
         highest_energy = energy;
         highest_hit = hit;
      }
   }
   if (highest_hit == -1) return true;

   int clover = Inner6MVN[highest_hit] / 4;

   double addback_energy = 0.0;
   for (int hit = 0; hit < multiplicity; hit++) {
      if (Inner6MV[hit] <= 150) continue;

      double aligned_time = DeltaTV[hit] - time_shift_by_detector[Inner6MVN[hit]];
      //if (aligned_time < 30900 || aligned_time > 32200) continue;

      if (Inner6MVN[hit] / 4 == clover) {
         addback_energy += calibration_slope[Inner6MVN[hit]] * Inner6MV[hit] + calibration_intercept[Inner6MVN[hit]];
      }
   }

   histogram_addback->Fill(addback_energy);

   return true;
}

void Exogam_Addback::SlaveTerminate()
{
}

void Exogam_Addback::Terminate()
{
   histogram_addback = dynamic_cast<TH1F*>(fOutput->FindObject("histogram_addback"));
   //histogram_no_addback = dynamic_cast<TH1F*>(fOutput->FindObject("histogram_no_addback"));

   TCanvas *canvas_addback = new TCanvas("canvas_addback", "canvas_addback", 800, 600);
   histogram_addback->Draw();

  // TCanvas *canvas_no_addback = new TCanvas("canvas_no_addback", "canvas_no_addback", 800, 600);
  // histogram_no_addback->Draw();

   TFile output_file("Exogam_Addback_histogram.root", "RECREATE");
   histogram_addback->Write();
   output_file.Close();
}