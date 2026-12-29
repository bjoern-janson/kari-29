// Enumerate all 25-bit right cones for each center phase. Each signature
// specifies the required left bit for each of the next 25 updates.
#include <cstdint>
#include <iostream>
#include <vector>
int main() {
    constexpr unsigned N=25;
    for (unsigned c=0;c<2;++c) {
        std::vector<uint32_t> freq(1u<<N);
        for (uint32_t r=0;r<(1u<<N);++r) {
            uint32_t x=r, sig=0;
            for (unsigned i=0;i<N;++i) {
                unsigned b=c^(i&1);
                unsigned l=(1-b)^(b|(x&1));
                sig|=l<<i;
                x=((x<<1)|b)^(x|(x>>1));
            }
            ++freq[sig];
        }
        for (unsigned i=0;i<freq.size();++i)
            if (freq[i]) std::cout<<c<<' '<<i<<' '<<freq[i]<<'\n';
    }
}
