# LFRic Apps environments

Spack environments with everything LFRic Apps needs to be compiled and run from
a source checkout: the `lfric-env` bundle package of this repository, with its
`workflow` (Rose and Cylc) and `rose_stem` (what rose-stem's script and
analysis tasks import) variants. Nothing is needed beyond Spack, its builtin
package repository and this one.

| Directory | Machine | MPI, HDF5, netCDF |
| --- | --- | --- |
| `.` | any | built by Spack (mpich), with Spack's default compiler |
| `isambard3/cray` | Isambard 3 (Cray EX, Grace) | the system Cray MPICH and Cray parallel HDF5/netCDF |
| `isambard3/spack` | Isambard 3 | built by Spack (mpich); one node only, as its MPI has no Slingshot or Slurm support |

`common.yaml` is included by all of them; `isambard3/gcc.yaml` pins Isambard 3's
GCC 14 for both of its variants.

## Build

Use a directory in place, as an independent environment: its `include:` paths
are relative, and `spack env create` would copy the manifest away from them.
Spack writes `spack.lock` and the view (`.spack-env/`) beside it.

```sh
spack env activate environments/lfric/isambard3/cray
spack concretize
spack install
```

Build on a compute node: the full stack takes a few hours on 16 cores.

## Use

```sh
spack env activate environments/lfric/isambard3/cray
```

puts the tools on `PATH` and sets `FC` and `LDMPI` to the MPI Fortran wrapper
(with `MPICH_CC`, `MPICH_CXX` and `MPICH_FC`, so that Cray MPICH's wrappers use
the GCC the libraries were built with, not the system's default), `CXX` to that
GCC's C++ compiler (LFRic uses it only to name the C++ runtime library to
link), `FPP`, and `FFLAGS`/`LDFLAGS` with each library's include and library
directories; `PFUNIT`, `PSYCLONE_CONFIG` and `LFRIC_ROSE_META_PATH` (the Rose
metadata of the LFRic release, for `rose app-upgrade`) come with the packages
that set them. `spack load lfric-env` does the same outside an environment.
Sources (`APPS_ROOT_DIR`, `CORE_ROOT_DIR`) are left to the suite.
