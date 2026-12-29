#include <cstdio>
#include "learned.hpp"
int main(){
    for(unsigned x=0;x<1024;x++){
        unsigned y;
        if(std::scanf("%u",&y)!=1 || base(x)!=y || extra(x)!=(y^(x&1))) return 1;
    }
    std::puts("Two learned C++ predictors passed all 1024 inputs each.");
}
