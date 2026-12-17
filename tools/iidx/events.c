// S5KRC1S group packet layout from dvs-exercise/tools/linux510/dvsview.c.
// Accumulate 2x2 bins, clipped to 255 events per capture.
#include <stdint.h>
#include <string.h>
static int col=-1;
static void group(uint8_t *out,int a,unsigned bits){
    if(a>=90 || col<0 || col>=960)return;
    while(bits){
        int y=a*8+__builtin_ctz(bits);
        uint8_t *v=out+(y/2)*480+col/2;
        if(*v<255)++*v;
        bits &= bits-1;
    }
}
void unpack(uint32_t *p,uint8_t *out){
    memset(out,0,480*360);
    for(int line=0;line<128;line++,p+=2048){
        int j=0;
        for(;j<2048 && p[j];++j){
            unsigned w=__builtin_bswap32(p[j]);
            if(w>>31){
                int a=(w>>18)&127,off=(w>>26)&31;
                group(out,a,w&255);
                group(out,a+off,(w>>8)&255);
            }else if((w>>26)==1) col=w&2047;
        }
        memset(p,0,j*4);
#ifdef __aarch64__
        for(int k=0;k<j;k+=16)__asm__ volatile("dc cvac, %0"::"r"(p+k):"memory");
#endif
    }
#ifdef __aarch64__
    __asm__ volatile("dsb ish":::"memory");
#endif
}
