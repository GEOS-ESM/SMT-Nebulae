# GEOS: Local build with serialbox

This guide about running GEOS with serialbox on your machine. If you "just" want to run GEOS locally (i.e. without serialbox), have a look at [HowTo: GEOS local build and usage](./local_build_usage.md). In any case, we will heavily lean on that HowTo anyway.

Note in case you already have a [GEOS local install](./local_build_usage.md). It is recommended to have a separate GEOS installation for serialization with serialbox. This is mainly because it gets very cluttered with the extra `.SER` serialization files and locally modified `.F90` files (see below). People thus tend to have a separate GEOS (build in debug, i.e. no optimizations) and with the extra serialization statements.

## Prepare your environment

This guide uses [spack](https://spack.io) to create an environment in which we will compile and run both serialbox and GEOS.

- build a spack environment as [outlined here](./local_build_usage.md#prepare-your-environment)
- use [the "serialbox spack.yaml"](./geos_local/spack_serialbox.yaml)
- or just add `boost` to your "normal geos" spack environment

## Compile serialbox

With the above `spack` environment, you should have everything to compile serialbox.

- activate the spack environment: `spack env activate -p geos-serialbox`
- pull serialbox from Florian's fork, branch [feature/dataijkbuff](https://github.com/FlorianDeconinck/serialbox/tree/feature/data_ijkbuff)
- build serialbox [see docs](https://gridtools.github.io/serialbox/Building.html)
    - turn on Fortran: `-DSERIALBOX_ENABLE_FORTRAN=ON`
    - turn off examples: `-DSERIALBOX_EXAMPLES=OFF`

```bash
cd serialbox
mkdir build install
cd build
cmake -DCMAKE_INSTALL_PREFIX=../install -DSERIALBOX_ENABLE_FORTRAN=ON -DSERIALBOX_EXAMPLES=OFF ..
make install -j 10
```

-> serialbox (the .so) is now in `install/lib`

## Compile GEOS with serialbox

With the `spack` environment and serialbox, you now have everything to compile GEOS with serialbox.

- Compile GEOS as [outlined here](./local_build_usage.md#compile-geos)
- after `mepo clone`, switch to development branches used for serialization (e.g. with `*.SER` files under version control)
- then, run `pp_ser` to generate annotated `*.F90` files from `*.SER` files
    - as explained in [the validation guide](./validation_basics.md#generate-data-using-serialbox)
    - `python /PATH_TO_SERIALBOX/src/serialbox-python/pp_ser/pp_ser.py ./microphysics.F90.ser -o ./microphysics.F90`
- and take [this cmake_serialbox.sh](./geos_local/cmake_serialbox.sh)
    - compared to the ["standard cmake"](./geos_local/cmake.sh), we add `-DBUILD_SERIALBOX_SER=ON` and set `SERIALBOX_ROOT`
    - make sure to configure `/path/to/your/serialbox/install` to where you installed serialbox
    - use a debug build (i.e. no optimizations) for stable results
- run `make.sh` as [normal](./local_build_usage.md#compile-geos): `./make.sh debug .`

## Create & run an experiment

- Setup an experiment as outlined in [GEOS HowTo](./local_build_usage.md#setup-an-experiment)
- Make sure to only [run one timestep](./local_build_usage.md#running-one-timestep-instead-of-one-day)
- Run your experiment as outlined in [GEOS HowTo](./local_build_usage.md#running-your-geos-experiment)
- Check / Copy out the serialized output
    - Assuming `!$ser init directory='./serialized_data/' prefix='Generator' mpi_rank=mpi_rank unique_id=.true.`
    - you should see `scratch/serialized_data/` inside the experiment
    - these are the raw serialbox binary dumps (pretty much not useable in this form)
- Convert the raw serialbox data to netCDF format with `ndsl-serialbox_to_netcdf` (part of NDSL)
    - build NDSL with the `serialbox` extra
    - call `ndsl-serialbox_to_netcdf [flags] path/to/experiment/scratch/serialized_data [output_dir]`
    - assuming a c24 run with `NX=1` and `NY=6`, pass the following flags `--npx 25 --npy 25 --layout 1 1 --grid-type 0`
    - the output directory `[output_dir]` doesn't need to exist yet
    - for the translate test system, store an `input.nml` with grid type and layout in `[output_dir]` (see below)

## Configuration file (namelist)

Translate tests need a config file ("namelist", `input.nml`) to read some configurations from. The values of this config file are spread in a couple of config files that drive a GEOS run. In addition, some values are hard-coded and/or (silently) overwritten in code based on other config values. The only reliable way to get "the full namelist" is to look at the model output ([how to save output](./local_build_usage.md#save-commandline-output)); the final values are printed on the commandline, looking something like this

```none
FV3 grid_name: Gnomonic
FV3 grid_file: Inline
FV3 grid_type:  0
 FV3 Momentum (or KE) options:
FV3 hord_mt:   5
FV3 kord_mt:   9
FV3 kord_wz:   9
 FV3 Vorticity & w transport options:
FV3 hord_vt:   6
 FV3 Heat & air mass (delp) transport options:
FV3 hord_tm:   6
FV3 hord_dp:  -6
FV3 kord_tm:   9
 FV3 Tracer transport options:
FV3 ncnst:  45
FV3 hord_tr:   8
FV3 kord_tr:   9
FV3 lim_fac: 1.00000
 FV3 Damping options:
FV3 nord:   2
FV3 dddmp: 0.20000
FV3 d2_bg: 0.00000
FV3 d4_bg_top: 0.12000
FV3 d4_bg_bot: 0.12000
FV3 vtdm4: 0.01000
FV3 d2_bg_k1: 0.20000
FV3 d2_bg_k2: 0.10000
FV3 d2_divg_max_k1: 0.15000
FV3 d2_divg_max_k2: 0.08000
FV3 damp_k_k1: 0.20000
FV3 damp_k_k2: 0.12000
FV3 do_sat_adj: F
FV3 do_vort_damp: T
FV3 beta:  0.0000
FV3 n_zfilter:  21
FV3 n_sponge:   9
FV3 d_ext: 0.00000
FV3 nwat:   3
FV3 p_fac: 0.05000
FV3 a_imp: 1.00000
FV3 dz_min: 3.00000
 FV3 Splitting options:
FV3 n_split:   2
FV3 m_split: 226
FV3 k_split:   1
FV3 q_split:   0
 FV3 Grid options:
FV3 npx:   25
FV3 npy:   25
FV3 npz:   72
FV3 ntiles:    6
 FV3 Additional options:
FV3 nf_omega:       1
FV3 fv_sg_adj:    1800
FV3 na_init:       0
FV3 d_con: 1.00000
FV3 consv_te: 1.00000
FV3 delt_max: 0.00200
FV3 ke_bg: 0.00000
 FV3 Rayleigh Damping Options:
FV3 RF_fast: F
FV3 tau:  4.0000
FV3 rf_cutoff:    25.0
 FV3 Logical options:
FV3 external_eta: T
FV3 fill: T
FV3 fill_dp: F
FV3 fill_wz: F
FV3 exact_sum: 1
FV3 adjust_dry_mass: T
FV3 remap_option:    0
FV3 gmao_remap:    0
FV3 gmao_top_bc: T
FV3 gmao_bot_bc: T
FV3 z_tracer: T
FV3 hydrostatic: F
FV3 phys_hydrostatic: T
FV3 hybrid_z: F
FV3 Make_NH: F
FV3 make_hybrid_z: F
FV3 a2b_ord:    4
FV3 c2l_ord:    4
```

translate those into an `input.nml` looking something like this

```nml
&fv_core_nml
 grid_type = 0
 layout = 1, 1
 npx = 25
 npy = 25
 npz = 181
 (...)
/
```

Note: there _might_ be a script somewhere that is capable of doing the translation automatically. If anyone knows, it's Florian.
