#define Time_Alignment_cxx

#include "Time_Alignment.h"
#include <TH2.h>
#include <TStyle.h>
#include <TCanvas.h>
#include <iostream>
#include <cmath>

void Time_Alignment::Begin(TTree * /*tree*/)
{
   TString option = GetOption();
}

void Time_Alignment::SlaveBegin(TTree * /*tree*/)
{
   TString option = GetOption();

   histogram_Exogam_tv_vs_crystal = new TH2F("h2",
                                            "DeltaTV:ExogamMVN;ExogamMVN;DeltaTV",
                                            32, -0.5, 31.5,
                                            1000, 28000, 34000);
   fOutput->Add(histogram_Exogam_tv_vs_crystal);
   std::cout<<"test"<<endl;
}

// bool Time_Alignment::Process(Long64_t entry)
// {
//    fReader.SetLocalEntry(entry);

//    int Exogam_multiplicity = *Inner6MVM;
//    if (Exogam_multiplicity < 2) return true;   //Maybe try the multiplicity and put mult 1 and see how it looks
//    // for (int hit_index = 0; hit_index < Exogam_multiplicity; hit_index++) {
      
//    //    float Exogam_energy = Inner6MV[hit_index];
//    //    float Exogam_time = DeltaTV[hit_index];
//    //    unsigned short crystal_number = Inner6MVN[hit_index];
//    //    if (crystal_number != 8 && crystal_number != 9 && crystal_number != 10 && crystal_number != 11 &&
//    //    crystal_number != 20 && crystal_number != 21 && crystal_number != 22 && crystal_number != 23) continue;

//    //    if (Exogam_energy > 0 && Exogam_time > 0) {
//    //       histogram_Exogam_tv_vs_crystal->Fill(crystal_number, Exogam_time);

         
//    //    }
//    // }
//    // std::cout<<endl;
//    // return true;

//       for (int first_index = 0; first_index < Exogam_multiplicity; first_index++) {
//       for (int second_index = first_index + 1; second_index < Exogam_multiplicity; second_index++) {

//          if (Inner6MVN[first_index] != Inner6MVN[second_index]) continue;
//          //if (Inner6MV[first_index] == Inner6MV[second_index]) double_trigger++;
//          std::cout<<"Multcristal"<<endl;
//          if (fabs(Inner6MV[first_index] - Inner6MV[second_index]) <= 20.0){
//              double_trigger++;
//              std::cout<<"plus";
//          }
//       }
//    }
//    return true;
// }

// bool Time_Alignment::Process(Long64_t entry)
// {
//    fReader.SetLocalEntry(entry);

//    int Exogam_multiplicity = *Inner6MVM;

//    for (int current_index = 0; current_index < Exogam_multiplicity; current_index++) {
//       for (size_t previous_index = 0; previous_index < previous_crystal_numbers.size(); previous_index++) {

//          if (Inner6MVN[current_index] != previous_crystal_numbers[previous_index]) continue;

//          if (fabs(Inner6MV[current_index] - previous_energies[previous_index]) <= 20.0) double_trigger++;
//       }
//    }

//    previous_crystal_numbers.clear();
//    previous_energies.clear();
//    for (int current_index = 0; current_index < Exogam_multiplicity; current_index++) {
//       previous_crystal_numbers.push_back(Inner6MVN[current_index]);
//       previous_energies.push_back(Inner6MV[current_index]);
//    }

//    return true;
// }

// bool Time_Alignment::Process(Long64_t entry)
// {
//    fReader.SetLocalEntry(entry);

//    int Exogam_multiplicity = *Inner6MVM;

//    for (int hit_index = 0; hit_index < Exogam_multiplicity; hit_index++) {

//       float Exogam_energy = Inner6MV[hit_index];
//       float Exogam_time = DeltaTV[hit_index];
//       unsigned short crystal_number = Inner6MVN[hit_index];

//       if (crystal_number != 10) continue;

//       if (Exogam_energy > 0 && Exogam_time > 0) {
//          histogram_Exogam_tv_vs_crystal->Fill(crystal_number, Exogam_time);

//          if (Exogam_time >= 31000.0 && Exogam_time < 32312.0) {
//             left_energy_sum += Exogam_energy;
//             left_counter++;
//          } else if (Exogam_time >= 32312.0 && Exogam_time < 33624.0) {
//             right_energy_sum += Exogam_energy;
//             right_counter++;
//          }
//       }
//    }

//    return true;
// }

bool Time_Alignment::Process(Long64_t entry)
{
   fReader.SetLocalEntry(entry);

   int Exogam_multiplicity = *Inner6MVM;

   for (int hit_index = 0; hit_index < Exogam_multiplicity; hit_index++) {

      float Exogam_energy = Inner6MV[hit_index];
      float Exogam_time = DeltaTV[hit_index];
      unsigned short crystal_number = Inner6MVN[hit_index];

      if (Exogam_energy > 100 && Exogam_time > 0) {
         histogram_Exogam_tv_vs_crystal->Fill(crystal_number, Exogam_time);
      }
   }

   return true;
}

void Time_Alignment::SlaveTerminate()
{
}
//in terminate i can write out 
void Time_Alignment::Terminate()
{
   histogram_Exogam_tv_vs_crystal = dynamic_cast<TH2F*>(fOutput->FindObject("h2"));
  // cout << "double_trigger = " << double_trigger << endl;

   //   cout << "left:  counts = " << left_counter
   //      << "  mean energy = " << (left_counter > 0 ? left_energy_sum / left_counter : 0.0) << endl;
   // cout << "right: counts = " << right_counter
   //      << "  mean energy = " << (right_counter > 0 ? right_energy_sum / right_counter : 0.0) << endl;

   // TCanvas *canvas = new TCanvas("canvas_Exogam_tv", "DeltaTV vs ExogamMVN", 900, 700);
   // histogram_Exogam_tv_vs_crystal->Draw("colz");
   // canvas->Update();

   // TFile output_file("DeltaTV_ExogamMVN_Mult_1.root", "RECREATE");
   // histogram_Exogam_tv_vs_crystal->Write();
   // output_file.Close();

   TFile output_file("DeltaTV_ExogamMVN_energy_thresh_100.root", "RECREATE");
   histogram_Exogam_tv_vs_crystal->Write();
   output_file.Close();
}