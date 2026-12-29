#include <cstdio>
#include <random>
#include <cstdint>
int main(){
    std::mt19937_64 random(27);
    int best=0;
    for(int i=0;i<100000000;++i){
        uint64_t a=random(),b=random(),c=random(),d=random(),x=a,y=b,z=c,w=d;
        for(int t=0;t<=238;t++){
            if(t%2==0 && (x&1)!=((t/2)%2)){
                if(t>best){best=t; printf("%d %d %016lx%016lx%016lx%016lx\n",i,t,d,c,b,a);fflush(stdout);}
                if(t==238)return 0;
                break;
            }
            auto xn=((x<<1)|(t&1))^(x|(x>>1)|(y<<63));
            auto yn=((y<<1)|(x>>63))^(y|(y>>1)|(z<<63));
            auto zn=((z<<1)|(y>>63))^(z|(z>>1)|(w<<63));
            w=((w<<1)|(z>>63))^(w|(w>>1));
            x=xn;y=yn;z=zn;
        }
    }
}
