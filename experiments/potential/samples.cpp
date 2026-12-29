#include <algorithm>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <random>
#include <vector>
#include <cassert>
using namespace std;
using U=uint64_t;
constexpr int N=4096, W=N/64;
int main(){
 mt19937_64 rnd(29);
 ofstream file("witnesses.txt");
 for(int trial=0;trial<8192;trial++){
    U r[W],a[W]={},b[W]={};
    for(U& v:r)v=rnd();
    if(trial==0)for(U& v:r)v=0;
    if(trial==13||trial==372){file<<trial;for(U v:r)file<<" "<<v;file<<"\n";}
    for(int t=0;t<N;t++){
        int c=t&1;
        a[t/64]|=U(c)<<(t%64);
        b[t/64]|=U((1-c)^(c|(r[0]&1)))<<(t%64);
        U carry=c;
        for(int j=0;j<(N-t+63)/64;j++){
            U v=r[j];
            r[j]=((v<<1)|carry)^(v|(v>>1)|(j==W-1?0:r[j+1]<<63));
            carry=v>>63;
        }
    }
    U out[W]={};
    for(int i=0;i<N;i++){
        out[i/64]|=(b[0]&1)<<(i%64);
        for(int j=0;j<(N-i+63)/64;j++){
            U v=b[j];
            b[j]=((v>>1)|(j==W-1?0:b[j+1]<<63))^(v|a[j]);
            a[j]=v;
        }
    }
    cout<<trial;
    for(U v:out)cout<<" "<<v;
    cout<<"\n";
 }
}
