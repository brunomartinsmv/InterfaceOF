from __future__ import annotations

from pathlib import Path

from app.core.environment_adapter import EnvironmentAdapter
from app.models.project_config import ProjectConfig


def test_environment_adapter_host_and_bash():
    adapter = EnvironmentAdapter()
    host = adapter.host_kind()
    assert host in {"linux", "macos", "windows", "wsl"}
    bash = adapter.resolve_bash()
    assert "bash" in bash


def test_environment_adapter_sanitize_label():
    adapter = EnvironmentAdapter()
    assert adapter.sanitize_label("blockMesh") == "blockMesh"
    assert adapter.sanitize_label("foamRun --parallel") == "foamRun_--parallel"
    assert adapter.sanitize_label("  ") == "command"


def test_environment_adapter_to_wsl_path():
    adapter = EnvironmentAdapter()
    windows_path = Path("C:/Users/bruno/case_001/script.sh")
    wsl_p = adapter.to_wsl_path(windows_path)
    # Deve converter letra de unidade Windows C: -> /mnt/c
    assert wsl_p.startswith("/mnt/c")


def test_environment_adapter_build_activation_lines():
    adapter = EnvironmentAdapter()
    config = ProjectConfig(
        activation_enabled=True,
        activation_mode="source_command",
        activation_command="source /opt/openfoam/etc/bashrc",
    )
    lines = adapter.build_activation_lines(config)
    assert any("source /opt/openfoam/etc/bashrc" in line for line in lines)


def test_environment_adapter_probes_solver_not_wrapper():
    adapter = EnvironmentAdapter()
    config = ProjectConfig(
        internal_stage_commands=[
            "mpirun -np 4 missingOpenFoamSolver -parallel",
            "env -u FOO BAR=1 missingPimpleFoam",
            "srun -u -n 2 missingInterFoam",
        ]
    )
    assert adapter._configured_stage_commands(config) == [
        "missingOpenFoamSolver",
        "missingPimpleFoam",
        "missingInterFoam",
    ]
    assert adapter.openfoam_on_path(config) is False
    probe = adapter.probe_openfoam(config)
    assert probe.ok is False
    assert "missingOpenFoamSolver" in probe.detail
