
#include "ns3/applications-module.h"
#include "ns3/core-module.h"
#include "ns3/internet-module.h"
#include "ns3/mobility-module.h"
#include "ns3/network-module.h"
#include "ns3/propagation-module.h"
#include "ns3/wifi-module.h"
#include <fstream>
#include <iostream>
using namespace ns3;
// input: n homes, k clients per home, n offered rates in Mb/s, then the full loss matrix in dB (APs 0..n-1, clients n + home*k + i)
int main(int argc,char**argv){
  std::string f="";double T=1.0,warm=1.0;uint32_t seed=1;int width=80;double txAp=23,txSta=18;bool up=false;
  CommandLine cmd;cmd.AddValue("f","layout file",f);cmd.AddValue("T","measured s",T);cmd.AddValue("seed","run",seed);cmd.AddValue("width","MHz",width);cmd.Parse(argc,argv);
  Config::SetDefault("ns3::StaWifiMac::MaxMissedBeacons",UintegerValue(100000)); // a client never leaves its access point because of missed beacons
  RngSeedManager::SetSeed(7);RngSeedManager::SetRun(seed);
  std::ifstream in(f);int n,k;in>>n>>k;std::vector<double>rate(n);for(auto&x:rate)in>>x;int m=n+n*k;std::vector<std::vector<double>>L(m,std::vector<double>(m));for(auto&r:L)for(auto&x:r)in>>x;
  Config::SetDefault("ns3::WifiPhy::CcaSensitivity",DoubleValue(-76));
  NodeContainer ap,sta;ap.Create(n);sta.Create(n*k);NodeContainer all(ap,sta);
  MobilityHelper mob;mob.SetMobilityModel("ns3::ConstantPositionMobilityModel");mob.Install(all);for(int i=0;i<m;i++)all.Get(i)->GetObject<MobilityModel>()->SetPosition(Vector(0.1*(i+1),0,0)); // distinct positions: the channel skips the loss for equal ones; the losses come from the matrix
  auto loss=CreateObject<MatrixPropagationLossModel>();loss->SetDefaultLoss(300);
  for(int i=0;i<m;i++)for(int j=0;j<i;j++)loss->SetLoss(all.Get(i)->GetObject<MobilityModel>(),all.Get(j)->GetObject<MobilityModel>(),L[i][j],true);
  auto ch=CreateObject<YansWifiChannel>();ch->SetPropagationLossModel(loss);ch->SetPropagationDelayModel(CreateObject<ConstantSpeedPropagationDelayModel>());
  YansWifiPhyHelper phy;phy.SetPreambleDetectionModel("ns3::ThresholdPreambleDetectionModel","MinimumRssi",DoubleValue(-76));phy.SetChannel(ch);phy.Set("ChannelSettings",StringValue(width==80?"{42, 80, BAND_5GHZ, 0}":"{36, 20, BAND_5GHZ, 0}"));phy.Set("Antennas",UintegerValue(2));phy.Set("MaxSupportedTxSpatialStreams",UintegerValue(2));phy.Set("MaxSupportedRxSpatialStreams",UintegerValue(2));
  WifiHelper w;w.SetStandard(WIFI_STANDARD_80211ax);w.SetRemoteStationManager("ns3::IdealWifiManager");
  NetDeviceContainer da,ds;InternetStackHelper is;is.Install(all);Ipv4AddressHelper ip;ip.SetBase("10.0.0.0","255.255.255.0");std::vector<Ipv4Address>addr;
  for(int i=0;i<n;i++){WifiMacHelper mac;Ssid s("h"+std::to_string(i));mac.SetType("ns3::ApWifiMac","Ssid",SsidValue(s),"BE_MaxAmpduSize",UintegerValue(256*1540));phy.Set("TxPowerStart",DoubleValue(txAp));phy.Set("TxPowerEnd",DoubleValue(txAp));auto a=w.Install(phy,mac,ap.Get(i));
    mac.SetType("ns3::StaWifiMac","Ssid",SsidValue(s));phy.Set("TxPowerStart",DoubleValue(txSta));phy.Set("TxPowerEnd",DoubleValue(txSta));NodeContainer c;for(int j=0;j<k;j++)c.Add(sta.Get(i*k+j));auto b=w.Install(phy,mac,c);ip.Assign(a);auto q=ip.Assign(b);for(int j=0;j<k;j++)addr.push_back(q.GetAddress(j));ip.NewNetwork();}
  uint32_t P=1448;std::vector<uint64_t>got(n,0);std::vector<std::vector<uint32_t>>H(n,std::vector<uint32_t>(1001,0));double t0=warm+0.02*n*k+0.1,t1=t0+0.3;
  auto U=CreateObject<UniformRandomVariable>();
  for(int i=0;i<n;i++)for(int j=0;j<k;j++){UdpServerHelper sv(9);auto z=sv.Install(sta.Get(i*k+j));z.Start(Seconds(0));
    z.Get(0)->TraceConnectWithoutContext("RxWithoutAddress",Callback<void,Ptr<const Packet>>(std::function<void(Ptr<const Packet>)>([&,i](Ptr<const Packet>q){double now=Simulator::Now().GetSeconds();if(now<t1)return;SeqTsHeader h;q->PeekHeader(h);double d=1000*(now-h.GetTs().GetSeconds());got[i]+=q->GetSize();H[i][std::min(1000,(int)d)]++;})));
    UdpClientHelper l(addr[i*k+j],9);l.SetAttribute("MaxPackets",UintegerValue(4294967295u));l.SetAttribute("Interval",TimeValue(MilliSeconds(5)));l.SetAttribute("PacketSize",UintegerValue(P));auto y=l.Install(ap.Get(i));y.Start(Seconds(warm+0.02*(i*k+j)));y.Stop(Seconds(t0));
    UdpClientHelper c(addr[i*k+j],9);double r=rate[i]/k;c.SetAttribute("MaxPackets",UintegerValue(4294967295u));c.SetAttribute("Interval",TimeValue(Seconds(P*8/(r*1e6))));c.SetAttribute("PacketSize",UintegerValue(P));auto x=c.Install(ap.Get(i));x.Start(Seconds(t0+0.02*U->GetValue()));}
  NeighborCacheHelper nc;nc.PopulateNeighborCache();
  Simulator::Stop(Seconds(t1+T));Simulator::Run();
  std::cout<<"RESULT";for(int i=0;i<n;i++)std::cout<<","<<got[i]*8/T/1e6;std::cout<<std::endl<<"DELAY95";for(int i=0;i<n;i++){uint64_t N=0,c=0;for(auto v:H[i])N+=v;int b=0;for(;b<1000&&c<0.95*N;b++)c+=H[i][b];std::cout<<","<<(N?b:-1);}std::cout<<std::endl;Simulator::Destroy();}
