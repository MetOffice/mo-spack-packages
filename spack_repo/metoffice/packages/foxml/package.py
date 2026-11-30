# -----------------------------------------------------------------------------
#  (C) Crown copyright Met Office. All rights reserved.
#  The file LICENCE, distributed with this code, contains details of the terms
#  under which the code may be used.
# -----------------------------------------------------------------------------

from spack.package import depends_on, version
from spack_repo.builtin.build_systems.cmake import CMakePackage


class Foxml(CMakePackage):
    """FoX - the Fortran/XML library.

    FoX is an XML library written in Fortran 95. It allows software
    developers to read, write and modify XML documents from Fortran
    applications without the complications of dealing with
    multi-language development.

    This is the andreww/fox library that LFRic needs. It is named foxml
    because the Spack builtin "fox" package is the unrelated FOX-toolkit C++
    GUI library (fox-toolkit.org).
    """

    homepage = "https://github.com/andreww/fox"
    git = "https://github.com/andreww/fox.git"

    version(
        "6f60cf1",
        commit="6f60cf178d0776b21406303e91f1e6b42ff0f204",
        preferred=True,
    )

    # FoX is Fortran 95; its CMake build also enables C.
    depends_on("c", type="build")
    depends_on("fortran", type="build")

    def cmake_args(self):
        # The examples copy their XML inputs into a shared directory with
        # PRE_BUILD commands, which race under parallel make ("Error copying
        # file .../examples/h2o.xml"). Nothing installs or uses them.
        return [self.define("FoX_ENABLE_EXAMPLES", False)]

    def setup_run_environment(self, env):
        """Setup custom variables in the generated module file"""

        # FoX installs its .mod files in <prefix>/include and libraries in
        # <prefix>/lib.
        env.prepend_path("FFLAGS", "-I" + self.spec.prefix.include, " ")
        env.prepend_path("CPPFLAGS", "-I" + self.spec.prefix.include, " ")
        env.prepend_path(
            "LDFLAGS",
            "-L" + self.spec.prefix.lib + " -Wl,-rpath=" + self.spec.prefix.lib,
            " ",
        )
