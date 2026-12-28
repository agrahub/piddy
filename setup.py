"""Build the Python package and optionally bundle its C shared library."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from setuptools import find_packages, setup
from setuptools.command.bdist_wheel import bdist_wheel
from setuptools.command.build_py import build_py
from setuptools.dist import Distribution

ROOT = Path(__file__).parent


class PiddyDistribution(Distribution):
    """Use the platform library directory for wheels that bundle native code."""

    def has_ext_modules(self) -> bool:
        return os.environ.get("PIDDY_BUILD_NATIVE", "0") == "1"


class BuildPyWithNativeLibrary(build_py):
    """Compile the portable C core into the installed package directory."""

    def run(self) -> None:
        super().run()
        if os.environ.get("PIDDY_BUILD_NATIVE", "0") != "1":
            return

        package_dir = Path(self.build_lib) / "piddy"
        package_dir.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            library_path = package_dir / "piddy.dll"
        elif sys.platform == "darwin":
            library_path = package_dir / "libpiddy.dylib"
        else:
            library_path = package_dir / "libpiddy.so"

        from setuptools._distutils.ccompiler import new_compiler
        from setuptools._distutils.sysconfig import customize_compiler

        compiler = new_compiler()
        customize_compiler(compiler)

        objects = compiler.compile(
            [str(ROOT / "src" / "piddy.c")],
            output_dir=str(Path(self.build_lib).parent / "temp-piddy"),
            include_dirs=[str(ROOT / "src")],
            extra_postargs=[] if sys.platform == "win32" else ["-fPIC"],
        )
        compiler.link_shared_object(objects, str(library_path))


class PlatformWheel(bdist_wheel):
    """Mark native-library wheels as platform-specific distributions."""

    def finalize_options(self) -> None:
        super().finalize_options()
        self.root_is_pure = os.environ.get("PIDDY_BUILD_NATIVE", "0") != "1"


setup(
    distclass=PiddyDistribution,
    packages=find_packages("src"),
    package_dir={"": "src"},
    include_package_data=True,
    cmdclass={"build_py": BuildPyWithNativeLibrary, "bdist_wheel": PlatformWheel},
)
