"""Wrapper para Android Debug Bridge (ADB) com timeouts e retries."""

import subprocess
import time
from typing import List, Optional, Tuple


class ADBWrapper:
    """Wrapper seguro para comandos ADB com timeout e retry."""

    DEFAULT_TIMEOUT = 30
    MAX_RETRIES = 3

    def __init__(self, logger=None):
        self.logger = logger

    def _log(self, msg: str, level: str = "debug"):
        if self.logger:
            getattr(self.logger, level)(msg)

    def check_installed(self) -> bool:
        """Verifica se ADB está instalado no sistema."""
        try:
            subprocess.run(
                ["adb", "--version"],
                capture_output=True,
                check=True,
                timeout=5,
            )
            return True
        except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
            return False

    def get_version(self) -> str:
        """Retorna a versão do ADB instalado."""
        try:
            result = subprocess.run(
                ["adb", "--version"],
                capture_output=True,
                text=True,
                check=True,
                timeout=5,
            )
            # Parse: "Android Debug Bridge version 1.0.41" ou similar
            for line in result.stdout.splitlines():
                if "version" in line.lower():
                    return line.split()[-1]
            return "unknown"
        except Exception:
            return "unknown"

    def check_device(self) -> bool:
        """Verifica se algum dispositivo está conectado."""
        devices = self.list_devices()
        return len(devices) > 0

    def list_devices(self) -> List[str]:
        """Lista IDs de dispositivos conectados."""
        try:
            result = subprocess.run(
                ["adb", "devices"],
                capture_output=True,
                text=True,
                check=True,
                timeout=10,
            )
            devices = []
            for line in result.stdout.strip().splitlines()[1:]:
                if line.strip() and "device" in line and "offline" not in line:
                    devices.append(line.split()[0])
            return devices
        except Exception as e:
            self._log(f"Erro ao listar devices: {e}", "error")
            return []

    def get_device_id(self) -> Optional[str]:
        """Retorna o ID do primeiro dispositivo conectado."""
        devices = self.list_devices()
        return devices[0] if devices else None

    def shell(
        self,
        command: str,
        timeout: int = DEFAULT_TIMEOUT,
        retries: int = 1,
    ) -> Tuple[bool, str, str]:
        """
        Executa um comando shell no dispositivo.

        Args:
            command: comando a executar
            timeout: timeout em segundos
            retries: número de tentativas

        Returns:
            (success, stdout, stderr)
        """
        last_error = ""
        for attempt in range(retries):
            try:
                result = subprocess.run(
                    ["adb", "shell", command],
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                )
                stdout = result.stdout.strip()
                stderr = result.stderr.strip()

                if result.returncode == 0:
                    return True, stdout, stderr

                last_error = stderr or stdout
                self._log(f"Comando falhou (tentativa {attempt + 1}): {last_error}", "debug")

            except subprocess.TimeoutExpired:
                last_error = "Timeout"
                self._log(f"Timeout no comando: {command}", "warning")
            except Exception as e:
                last_error = str(e)
                self._log(f"Erro no comando: {e}", "error")

            if attempt < retries - 1:
                time.sleep(1)

        return False, "", last_error

    def get_prop(self, prop: str) -> str:
        """Obtém uma propriedade do sistema (getprop)."""
        success, stdout, _ = self.shell(f"getprop {prop}", timeout=10)
        return stdout.strip() if success else ""

    def list_packages(self, user: int = 0) -> List[str]:
        """Lista todos os packages instalados para um usuário."""
        success, stdout, _ = self.shell(f"pm list packages --user {user}", timeout=30)
        if not success:
            return []
        packages = []
        for line in stdout.splitlines():
            line = line.strip()
            if line.startswith("package:"):
                packages.append(line.replace("package:", ""))
        return packages

    def uninstall_package(self, package: str, user: int = 0, timeout: int = 25) -> bool:
        """Desinstala um package para um usuário específico."""
        success, stdout, stderr = self.shell(
            f"pm uninstall --user {user} {package}",
            timeout=timeout,
            retries=2,
        )
        # ADB retorna "Success" no stdout quando funciona
        return success and "success" in stdout.lower()

    def disable_package(self, package: str, user: int = 0, timeout: int = 25) -> bool:
        """Desativa um package (alternativa quando não é possível desinstalar)."""
        success, stdout, _ = self.shell(
            f"pm disable-user --user {user} {package}",
            timeout=timeout,
        )
        return success and ("disabled" in stdout.lower() or "new state" in stdout.lower())

    def install_existing(self, package: str, user: int = 0) -> bool:
        """Reinstala um package que foi removido para o usuário."""
        success, stdout, _ = self.shell(
            f"cmd package install-existing --user {user} {package}",
            timeout=30,
        )
        return success and "installed" in stdout.lower()

    def enable_package(self, package: str, user: int = 0) -> bool:
        """Reativa um package desativado."""
        success, stdout, _ = self.shell(
            f"pm enable --user {user} {package}",
            timeout=15,
        )
        return success and "enabled" in stdout.lower()

    def is_package_installed(self, package: str, user: int = 0) -> bool:
        """Verifica se um package específico está instalado."""
        packages = self.list_packages(user=user)
        return package in packages

    def set_setting(self, namespace: str, key: str, value: str) -> bool:
        """Define uma configuração do sistema (settings put)."""
        success, _, _ = self.shell(
            f"settings put {namespace} {key} {value}",
            timeout=10,
        )
        return success

    def restart_server(self) -> bool:
        """Reinicia o servidor ADB."""
        try:
            subprocess.run(["adb", "kill-server"], capture_output=True, timeout=10)
            time.sleep(1)
            subprocess.run(["adb", "start-server"], capture_output=True, timeout=10)
            time.sleep(2)
            return True
        except Exception as e:
            self._log(f"Erro ao reiniciar ADB server: {e}", "error")
            return False
