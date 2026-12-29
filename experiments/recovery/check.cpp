#include <cstdint>
#include <array>
#include <cassert>
#include <iostream>
#include <fstream>
#include <vector>
#include <algorithm>
using namespace std;
using U=uint64_t;
struct Pair { U a,b; };
const char *tile[]={"0000001","1000011","0100110","1111101"};
int T(int j,int t){return tile[(t+112)%4][(224-j)%7]-'0';}
vector<array<int,2>> E;
int H;
U mask;
Pair bg[4][28];
// Experiment 31 diagonal difference update. Low bits are the earliest delays.
Pair step(Pair p,int j,int m){
    auto [a,b]=bg[m%4][j%28];
    return {p.b, (p.b^(a|b)^((a^(p.b<<1))|(b^(p.a<<2))))&mask};
}
int peak,latest,where,idx;
U countRows,words,witness;
void score(U bits,int m,U word){
    int d=m%7?m%7-7:0;
    bool crossed=false;
    for(int u=0;u<H;u++){
        d+=1-7*int((bits>>u)&1);
        if(!crossed && d<=-7){crossed=true;latest=max(latest,u+1);}
        if(crossed && d>peak){peak=d;where=m;idx=u+1;witness=word;}
    }
    assert(crossed);
    ++countRows;
}
void evaluate(int m,U x){
    ++words;
    U a=0,b=x;
    for(int u=0;u<H;u++)a|=U(m<0?1-u%2:T(1,m+u))<<u;
    if(m<0){
        U bits=0;
        for(int u=0;u<H;u++){
            bits|=(b&1)<<u;
            U c=(b>>1)^(b|a);a=b;b=c;
        }
        score(bits,0,x);return;
    }
    Pair p{0,a^x};
    for(int j=1;j<=m;j++)p=step(p,j,m);
    // At repeated offsets, the graph and background recur every 28 sites.
    // Require exact closure of both windows before accepting a family.
    Pair initial=p;
    int offset=m;
    do{
        Pair r=p; U bits=0;
        for(int u=0;u<H;u++){
            int j=m+1+u;
            bits|=(((r.b>>u)&1)^T(j,0))<<u;
            r=step(r,j,m);
        }
        score(bits,offset,x);
        if(m<40)break;
        for(int j=m+1;j<=m+28;j++)p=step(p,j,m);
        offset+=28;
        assert(offset<1000000000);
    }while(p.a!=initial.a || p.b!=initial.b);
}
void paths(int m,int q,int i,U x){
    if(i==H){evaluate(m,x);return;}
    for(int v=0;v<=1;v++){
        if(!i && m>=0 && v==T(1,m))continue;
        if(E[q][v]>=0)paths(m,E[q][v],i+1,x|(U(v)<<i));
    }
}
int main(int argc,char**argv){
    assert(argc==2);H=stoi(argv[1]);assert(H>=18 && H<=60);
    mask=(U(1)<<H)-1;
    ifstream f("../support/graph.txt");int a,b;
    while(f>>a>>b){assert(max(a,b)>=0);E.push_back({a,b});}
    assert(E.size()==29747);
    for(int m=0;m<4;m++)for(int j=0;j<28;j++)for(int u=0;u<H;u++){
        bg[m][j].a|=U(T(j,m-j+u))<<u;
        bg[m][j].b|=U(T(j-1,m-j+u))<<u;
    }
    int q=0,entry=-1;
    cout<<"H m words cases latest_cross peak offset length_after_match word"<<endl;
    for(int m=-1;m<68;m++){
        if(m==40)entry=q;
        peak=-999;latest=0;words=countRows=0;
        paths(m,m<0?1:q,0,0);
        if(words)cout<<H<<" "<<m<<" "<<words<<" "<<countRows<<" "<<latest<<" "<<peak<<" "<<where<<" "<<idx<<" "<<witness<<endl;
        if(m>=0){q=E[q][T(1,m)];assert(q>=0);}
    }
    assert(q==entry);
}
