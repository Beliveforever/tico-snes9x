cmake_minimum_required(VERSION 3.21)
project(WoPlay_Snes9x LANGUAGES C CXX)
set(CMAKE_CXX_STANDARD 17)
if(UNIX AND NOT CMAKE_CROSSCOMPILING)
    set(CMAKE_POSITION_INDEPENDENT_CODE ON)
endif()
get_filename_component(ROOT "${CMAKE_CURRENT_SOURCE_DIR}/.." ABSOLUTE)
set(FRONTEND "${ROOT}/../GBAStationEX" CACHE PATH "WoPlay SDK")
set(HOST_ROOT "${ROOT}/../woplay-mgba" CACHE PATH "Shared WoPlay Vulkan host")
set(HOST "${HOST_ROOT}/gbastation")
set(TICO "${HOST_ROOT}/tico")
find_program(WOPLAY_PYTHON NAMES python3 python py NO_CMAKE_FIND_ROOT_PATH REQUIRED)
option(WOPLAY_SNES9X2005 "Build the independent Snes9x 2005 module" OFF)
set(resources "${CMAKE_CURRENT_BINARY_DIR}/module-resources")
file(GLOB language_sources CONFIGURE_DEPENDS "${ROOT}/tico/lang/*.json" "${TICO}/lang/*.json")
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS prepare_resources.py
    "${ROOT}/tico/module/settings.json" "${TICO}/module/settings.json" ${language_sources})
execute_process(COMMAND "${WOPLAY_PYTHON}" "${CMAKE_CURRENT_SOURCE_DIR}/prepare_resources.py"
    "${ROOT}/tico" "${TICO}" "${resources}" "${WOPLAY_SNES9X2005}" COMMAND_ERROR_IS_FATAL ANY)
set(IMGUI "${FRONTEND}/third_party/imgui")
set(GBS_CORE_SDK_ONLY ON CACHE BOOL "" FORCE)
set(BUILD_SHARED_LIBS OFF CACHE BOOL "" FORCE)
find_package(Threads REQUIRED)
add_subdirectory("${FRONTEND}" sdk EXCLUDE_FROM_ALL)
set(GBS_THIRD_PARTY "${FRONTEND}/third_party")
set(GBS_VULKAN_GLASS ON)
include("${FRONTEND}/cmake/dependencies/GlassShaders.cmake")
foreach(option ENABLE_OPT ENABLE_HLSL ENABLE_GLSLANG_BINARIES GLSLANG_TESTS BUILD_EXTERNAL ENABLE_SPVREMAPPER GLSLANG_ENABLE_INSTALL)
    set(${option} OFF CACHE BOOL "" FORCE)
endforeach()
if(GBS_PLATFORM STREQUAL "switch")
    set(CMAKE_DISABLE_PRECOMPILE_HEADERS ON)
endif()
add_subdirectory("${TICO}/deps/glslang" glslang EXCLUDE_FROM_ALL)

set(LRC "${ROOT}/libretro/libretro-common")
if(WOPLAY_SNES9X2005)
    set(legacy "${CMAKE_CURRENT_SOURCE_DIR}/snes9x2005/upstream")
    set(legacy_files
        c4.c c4emu.c cheats2.c cheats.c clip.c cpu.c
        cpuexec.c cpuops.c data.c dma.c dsp1.c fxemu.c
        fxinst.c gfx.c getset.c globals.c memmap.c obc1.c
        ppu.c sa1.c sa1cpu.c sdd1.c sdd1emu.c seta010.c
        seta011.c seta018.c seta.c spc7110.c spc7110dec.c srtc.c
        tile.c apu.c soundux.c spc700.c
    )
    list(TRANSFORM legacy_files PREPEND "${legacy}/source/")
    add_library(snes9x_core STATIC snes_memory.c "${legacy}/libretro.c" ${legacy_files})
    target_include_directories(snes9x_core PRIVATE "${legacy}" "${legacy}/source" "${legacy}/libretro-common/include")
    target_compile_definitions(snes9x_core PRIVATE __LIBRETRO__ LOAD_FROM_MEMORY)
    target_compile_options(snes9x_core PRIVATE -fno-strict-aliasing -fwrapv)
    set(module_descriptor "${CMAKE_CURRENT_SOURCE_DIR}/snes9x2005/module.json")
    set(target woplay-snes9x2005)
    set(core_name "Snes9x 2005")
    install(FILES "${legacy}/copyright" DESTINATION . RENAME LICENSE-Snes9x.txt)
else()
add_library(snes9x_core STATIC snes_memory.c
    "${ROOT}/c4emu.c"
    "${ROOT}/msu1.c"
    "${ROOT}/zipfile.c"
    "${ROOT}/srtc.c"
    "${ROOT}/obc1.c"
    "${ROOT}/bsflash.c"
    "${ROOT}/tile.c"
    "${ROOT}/bsx.c"
    "${ROOT}/spc7110.c"
    "${ROOT}/fxemu.c"
    "${ROOT}/sdd1.c"
    "${ROOT}/seta.c"
    "${ROOT}/sa1hw.c"
    "${ROOT}/dsp.c"
    "${ROOT}/filter/snes_ntsc.c"
    "${ROOT}/apu/apu.cpp"
    "${ROOT}/apu/bapu/dsp/sdsp.cpp"
    "${ROOT}/apu/bapu/smp/smp.cpp"
    "${ROOT}/apu/bapu/smp/smp_state.cpp"
    "${ROOT}/cheats2.cpp"
    "${ROOT}/clip.cpp"
    "${ROOT}/controls.cpp"
    "${ROOT}/cpu.cpp"
    "${ROOT}/cpuexec.cpp"
    "${ROOT}/cpuops.cpp"
    "${ROOT}/crosshairs.cpp"
    "${ROOT}/dma.cpp"
    "${ROOT}/gfx.cpp"
    "${ROOT}/globals.cpp"
    "${ROOT}/loadzip.cpp"
    "${ROOT}/memmap.cpp"
    "${ROOT}/ppu.cpp"
    "${ROOT}/sa1.cpp"
    "${ROOT}/sa1cpu.cpp"
    "${ROOT}/snapshot.cpp"
    "${ROOT}/sha256.cpp"
    "${ROOT}/bml.cpp"
    "${ROOT}/fscompat.cpp"
    "${ROOT}/libretro/libretro.cpp"
    "${LRC}/compat/compat_posix_string.c"
    "${LRC}/compat/compat_strcasestr.c"
    "${LRC}/compat/compat_snprintf.c"
    "${LRC}/compat/compat_strl.c"
    "${LRC}/compat/fopen_utf8.c"
    "${LRC}/encodings/encoding_utf.c"
    "${LRC}/encodings/encoding_deflate.c"
    "${LRC}/file/file_path.c"
    "${LRC}/file/file_path_io.c"
    "${LRC}/streams/file_stream.c"
    "${LRC}/streams/file_stream_transforms.c"
    "${LRC}/string/stdstring.c"
    "${LRC}/time/rtime.c"
    "${LRC}/vfs/vfs_implementation.c"
    "${LRC}/vfs/vfs_hybrid.c"
    "${LRC}/file/retro_dirent.c"
)
target_include_directories(snes9x_core PRIVATE "${ROOT}" "${ROOT}/libretro" "${ROOT}/apu" "${ROOT}/apu/bapu" "${LRC}/include")
target_compile_options(snes9x_core PRIVATE -fno-strict-aliasing)
target_compile_definitions(snes9x_core PRIVATE __LIBRETRO__ ALLOW_CPU_OVERCLOCK HAVE_STRINGS_H)
set(module_descriptor "${CMAKE_CURRENT_SOURCE_DIR}/module.json")
set(target woplay-snes9x)
set(core_name Snes9x)
install(FILES "${ROOT}/LICENSE" DESTINATION . RENAME LICENSE-Snes9x.txt)
endif()
file(GLOB cheevos "${ROOT}/rcheevos/src/*.c" "${ROOT}/rcheevos/src/*/*.c")
list(FILTER cheevos EXCLUDE REGEX "rc_client_external\\.c$")
add_library(rcheevos STATIC ${cheevos})
target_include_directories(rcheevos PUBLIC "${ROOT}/rcheevos/include" PRIVATE "${ROOT}/libretro" "${LRC}/include")
target_compile_definitions(rcheevos PUBLIC RC_CLIENT_SUPPORTS_HASH PRIVATE md5_finish=rc_md5_finish)
set(core_definition WOPLAY_SNES9X)
set(core_libraries snes9x_core)
include("${HOST}/libretro_module.cmake")
if(WOPLAY_SNES9X2005)
    target_compile_definitions(${target} PRIVATE WOPLAY_OPTION_PREFIX="snes9x_2005_")
endif()
target_include_directories(${target} PRIVATE "${ROOT}/libretro")
install(FILES "${module_descriptor}" icon.png "${resources}/settings.json" DESTINATION .)
install(DIRECTORY "${resources}/lang" "${TICO}/shaders" "${ROOT}/tico/module/gamelists" DESTINATION .)
install(DIRECTORY "${FRONTEND}/assets/fonts" DESTINATION ui/assets)
install(FILES "${FRONTEND}/assets/frontend/focus_ring_gradient.png" "${FRONTEND}/assets/frontend/avatar-default.webp" DESTINATION ui/assets/frontend)
