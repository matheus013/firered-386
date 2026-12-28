SRC := ../vba-link/src
BUILD ?= build
CPPFLAGS += -DSDL -DC_CORE -DBKPT_SUPPORT -DSYSCONFDIR=\"/etc\" -I. -I$(SRC)/sdl $(shell pkg-config --cflags sdl2 libpng)
CXXFLAGS += -O2 -std=gnu++17 -fpermissive -Wno-register -Wno-write-strings -fno-strict-aliasing -MMD -MP
CORE := 2xSaI Cheats EEprom Flash GBA GBALink Gfx Globals Mode0 Mode1 Mode2 Mode3 Mode4 Mode5 RTC Sound Sram Text Util admame agbprint armdis bilinear bios elf expr-lex expr exprNode hq2x interframe motionblur pixel remote scanline simple2x unzip
GB := gbCheats GB gbDis gbGfx gbGlobals gbMemory gbPrinter gbSGB gbSound
OBJECTS := $(addprefix $(BUILD)/,$(addsuffix .o,$(CORE) $(GB) debugger memgzio SDL video))
LDLIBS += $(shell pkg-config --libs sdl2 libpng zlib) -lpthread -lrt

$(BUILD)/vba-modern: $(OBJECTS)
	$(CXX) $(LDFLAGS) $^ $(LDLIBS) -o $@

$(BUILD):
	mkdir -p $@

$(BUILD)/SDL.cpp: $(SRC)/sdl/SDL.cpp adapt_sdl.py | $(BUILD)
	python3 adapt_sdl.py $< $@

# Bound the debugger confirmation read to its local ten-byte array.
$(BUILD)/debugger.cpp: $(SRC)/sdl/debugger.cpp | $(BUILD)
	sed 's/fgets(buffer, 1024, stdin)/fgets(buffer, sizeof buffer, stdin)/g' $< > $@

$(BUILD)/debugger.o: $(BUILD)/debugger.cpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@

$(BUILD)/remote.o: CPPFLAGS += -include arpa/inet.h
vpath %.cpp $(SRC) $(SRC)/gb $(SRC)/sdl
$(BUILD)/SDL.o: $(BUILD)/SDL.cpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@

$(BUILD)/%.o: %.cpp | $(BUILD)
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@

$(BUILD)/memgzio.o: $(SRC)/memgzio.c | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -c $< -o $@

-include $(OBJECTS:.o=.d)

.PHONY: test
test: $(BUILD)/test_video
	$<

$(BUILD)/test_video: test_video.cpp $(BUILD)/video.o
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) $(LDFLAGS) $^ $(LDLIBS) -o $@
