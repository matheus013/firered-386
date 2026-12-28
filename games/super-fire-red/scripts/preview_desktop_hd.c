#include <SDL2/SDL.h>
#include <png.h>
#include <assert.h>
#include "pixel_hd.h"

static uint32_t pixels[240*160], hd[480*320];

int main(int argc, char **argv) {
    assert(argc == 4);
    png_image src = {.version=PNG_IMAGE_VERSION};
    assert(png_image_begin_read_from_file(&src,argv[1]));
    assert(src.width==240 && src.height==160);
    src.format=PNG_FORMAT_BGRA;
    assert(png_image_finish_read(&src,NULL,pixels,0,NULL));
    HdFrame(pixels,hd,240,160);
    SDL_Surface *screen=SDL_CreateRGBSurfaceWithFormat(0,960,640,32,SDL_PIXELFORMAT_ARGB8888);
    assert(screen);
    SDL_Renderer *renderer=SDL_CreateSoftwareRenderer(screen);
    assert(renderer);
    for(int i=0;i<2;++i){
        int w=i?480:240;
        SDL_Texture *tex=SDL_CreateTexture(renderer,SDL_PIXELFORMAT_ARGB8888,SDL_TEXTUREACCESS_STREAMING,w,i?320:160);
        assert(tex);
        assert(SDL_SetTextureScaleMode(tex,i?SDL_ScaleModeLinear:SDL_ScaleModeNearest)==0);
        assert(SDL_UpdateTexture(tex,NULL,i?hd:pixels,w*4)==0);
        assert(SDL_RenderCopy(renderer,tex,NULL,NULL)==0);
        SDL_RenderPresent(renderer);
        png_image out={.version=PNG_IMAGE_VERSION,.width=960,.height=640,.format=PNG_FORMAT_BGRA};
        assert(png_image_write_to_file(&out,argv[i+2],0,screen->pixels,screen->pitch,NULL));
        SDL_DestroyTexture(tex);
    }
    SDL_DestroyRenderer(renderer);
    SDL_FreeSurface(screen);
    return 0;
}
