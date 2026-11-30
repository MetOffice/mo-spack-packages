# -----------------------------------------------------------------------------
#  (C) Crown copyright Met Office. All rights reserved.
#  The file LICENCE, distributed with this code, contains details of the terms
#  under which the code may be used.
# -----------------------------------------------------------------------------

from spack.package import (
    default_args,
    depends_on,
    maintainers,
    variant,
    version,
    when,
)
from spack_repo.builtin.build_systems.bundle import BundlePackage


class LfricEnv(BundlePackage):
    """The software environment LFRic Apps is built and run in.

    Installs nothing itself: it gathers the libraries, code generators and tools
    an LFRic Apps release needs, so that `spack install lfric-env` (or an
    environment with it as its spec) gives everything needed to compile and run
    lfric_atm from a source checkout. Loading it (`spack load`, or activating an
    environment) sets the MPI Fortran wrapper as FC and LDMPI, pointed at the
    compiler the libraries were built with, and that compiler's C++ as CXX;
    each library's own run environment adds its include and library
    directories to FFLAGS and LDFLAGS.

    The version is the LFRic Apps release it is for.
    """

    homepage = "https://github.com/MetOffice/lfric_apps"

    maintainers("ickc")

    version("2026.07.1")

    variant(
        "workflow",
        default=True,
        description="Rose and Cylc, to run LFRic suites (and cylc gui)",
    )
    variant(
        "rose_stem",
        default=False,
        description="What lfric_apps' rose-stem scripts and analysis tasks import",
    )

    # Libraries
    depends_on("mpi")
    depends_on("hdf5+fortran+hl+mpi")
    depends_on("netcdf-c+mpi")
    depends_on("netcdf-fortran")
    depends_on("yaxt")
    depends_on("xios")
    depends_on("pfunit+mpi")
    depends_on("shumlib")
    depends_on("foxml")

    # Build tools: LFRic's make build, its Python code generators (PSyclone,
    # rose_picker) and the Rose metadata a suite's `rose app-upgrade` needs.
    depends_on("gmake", type="run")
    depends_on("pkgconf", type="run")
    depends_on("python+shared", type="run")
    depends_on("py-fparser", type="run")
    depends_on("py-psyclone", type="run")
    depends_on("py-jinja2", type="run")
    depends_on("py-pyyaml", type="run")
    depends_on("py-rose-picker", type="run")
    depends_on("lfric-rose-meta")

    with when("@2026.07.1"):
        depends_on("xios@2.2701")
        # The release's optimisation scripts import OMPParallelTrans from
        # psyclone.psyir.transformations, where PSyclone 3.3 moved it.
        depends_on("py-psyclone@3.3.1")
        depends_on("py-rose-picker@2026.07.1")
        depends_on("lfric-rose-meta@2026.07.1")

    with when("+workflow"), default_args(type="run"):
        # rose-stem in lfric_apps needs cylc-flow 8.6 (CYLC_WORKFLOW_SRC_DIR);
        # cylc-rose 1.7 is the plugin release for it and needs metomi-rose 2.6-2.7.
        depends_on("py-cylc-flow@8.6")
        depends_on("py-cylc-rose@1.7")
        depends_on("py-metomi-rose@2.6:2.7")
        depends_on("py-cylc-uiserver@1.9")

    with when("+rose_stem"), default_args(type="run"):
        # The checkers of rose-stem's scripts group: style_checker,
        # fortitude_linter, macro_chains_checker, the Python unit tests.
        depends_on("py-stylist")
        depends_on("py-fortitude")
        # ~default: the default variant pulls in numpy, scipy, pandas,
        # matplotlib and numba, and through numba LLVM.
        depends_on("py-networkx~default")
        depends_on("py-pytest")
        depends_on("py-ansimarkup")
        depends_on("py-colorama")
        # What the plot, validate_output_file_metadata and generate_weights
        # tasks import. Iris needs only dask's arrays; pandas' +performance
        # pulls in numba and LLVM.
        depends_on("py-numpy")
        depends_on("py-scipy")
        depends_on("py-matplotlib")
        depends_on("py-pandas~performance")
        depends_on("py-six")
        depends_on("py-netcdf4")
        depends_on("py-f90nml")
        depends_on("py-cartopy+plotting")
        depends_on("py-dask+array~dataframe~distributed")
        depends_on("py-scitools-iris")
        depends_on("py-mule")
        depends_on("py-um-packing")
        depends_on("py-um-utils")

    def setup_run_environment(self, env):
        """Point LFRic's build at the MPI compiler wrappers, and those at the
        compiler the libraries were built with."""
        mpi = self.spec["mpi"]
        xios = self.spec["xios"]
        # On PATH by name, as LFRic's build expects; an external MPI's bin is
        # not in an environment's view. LFRic picks its Fortran flags by the
        # wrapper's name (fortran/mpif90.mk).
        env.prepend_path("PATH", mpi.prefix.bin)
        env.set("FC", "mpif90")
        env.set("LDMPI", "mpif90")
        env.set("FPP", "cpp -traditional-cpp")
        # LFRic compiles no C++: CXX only names the C++ runtime library to link
        # for XIOS, chosen by CXX's name less any version suffix (g++-14 is g++).
        # An MPI wrapper is chosen by what its --version prints, which a
        # versioned compiler (g++-14) fails.
        env.set("CXX", xios["cxx"].package.cxx)
        # The wrappers compile with the compiler their MPI was configured with,
        # and an external MPI's (Cray MPICH's) is whatever gfortran is first on
        # PATH. LFRic has to be compiled with the compiler that wrote its
        # libraries' .mod files: point MPICH-derived wrappers at XIOS's.
        for lang, attr, var in (
            ("c", "cc", "MPICH_CC"),
            ("cxx", "cxx", "MPICH_CXX"),
            ("fortran", "fortran", "MPICH_FC"),
        ):
            if xios.has_virtual_dependency(lang):
                env.set(var, getattr(xios[lang].package, attr))
