#include <bit>
#include <cstdint>
#include <cstdio>
using Word=std::uint64_t;
#include "learned.hpp"

int reference(int frame){
    bool g[5][5]={};
    int pos=0,answer=0;
    for(int i=0;i<5;i++) for(int j=i+1;j<5;j++)
        g[j][i]=g[i][j]=(frame>>pos++)&1;
    pos=0;
    for(int i=0;i<5;i++) for(int j=i+1;j<5;j++){
        int common=0;
        for(int k=0;k<5;k++) common+=g[i][k]&&g[j][k];
        answer|=(common==1)<<pos++;
    }
    return answer;
}
int main(){
    bool seen[1024]={};
    int u,n=0;
    while(std::scanf("%d",&u)==1){
        if(u<0||u>=1024||seen[u]) return 2;
        seen[u]=true; n++;
    }
    int tested=0,pairs=0;
    for(int start=0;start<1024;start+=64){
        Word x[10]={},y[10]={};
        for(int j=0;j<10;j++) for(int k=0;k<64;k++)
            x[j]|=Word(((start+k)>>j)&1)<<k;
        generated(x,y);
        for(int k=0;k<64;k++){
            int b=start+k,force=0,truth=reference(b);
            for(int j=0;j<10;j++) force|=((y[j]>>k)&1)<<j;
            for(int a=0;a<1024;a++){
                if((a^force)!=(a^truth)) return 1;
                pairs++;
            }
            tested+=!seen[b];
        }
    }
    std::printf("%d queries, %d unseen frames, %d pairs checked\n",n,tested,pairs);
    return n==119 && tested==905 && pairs==1048576 ? 0 : 1;
}
