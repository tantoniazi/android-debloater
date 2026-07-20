"""Interface de terminal rica usando a biblioteca Rich."""

from typing import List

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Confirm, Prompt
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
from rich import box

from src.device import DeviceInfo, BRAND_DISPLAY_NAMES
from src.scanner import ScanResult, Package
from src.remover import RemovalResult


CATEGORY_LABELS = {
    "ads": "🚫 Anúncios",
    "tracking": "👁️  Tracking",
    "bloatware": "🗑️  Bloatware",
    "google": "🌐 Google",
    "thirdparty": "📱 Terceiros",
}

CATEGORY_COLORS = {
    "ads": "red",
    "tracking": "magenta",
    "bloatware": "yellow",
    "google": "blue",
    "thirdparty": "cyan",
}


class UI:
    """Interface de terminal rica."""

    def __init__(self):
        self.console = Console()
        self._progress = None
        self._progress_task = None

    # ─── Mensagens básicas ────────────────────────────────

    def info(self, msg: str):
        self.console.print(f"[cyan]ℹ[/cyan] {msg}")

    def success(self, msg: str):
        self.console.print(f"[green]✓[/green] {msg}")

    def warning(self, msg: str):
        self.console.print(f"[yellow]⚠[/yellow] {msg}")

    def error(self, msg: str):
        self.console.print(f"[red]✗[/red] {msg}")

    # ─── Displays ─────────────────────────────────────────

    def show_banner(self):
        """Banner de abertura."""
        banner = """[bold magenta]
╔══════════════════════════════════════════════════════════╗
║      📱 ANDROID DEBLOATER UNIVERSAL v1.0                ║
║      Remove bloatware & desativa anúncios               ║
╚══════════════════════════════════════════════════════════╝[/bold magenta]
"""
        self.console.print(banner)

    def show_brands(self):
        """Lista marcas suportadas."""
        table = Table(title="🎯 Marcas Suportadas", box=box.ROUNDED)
        table.add_column("Chave", style="cyan")
        table.add_column("Nome", style="white")

        for key, name in BRAND_DISPLAY_NAMES.items():
            if key != "unknown":
                table.add_row(key, name)

        self.console.print(table)

    def show_device_info(self, info: DeviceInfo):
        """Mostra informações do dispositivo detectado."""
        table = Table(box=box.ROUNDED, show_header=False, title="📱 Dispositivo Detectado")
        table.add_column(style="cyan bold", width=15)
        table.add_column(style="white")

        table.add_row("Marca", f"[bold]{info.brand_display}[/bold] ({info.brand})")
        if info.model_name and info.model_name != info.model:
            table.add_row("Modelo", f"{info.model_name} ({info.model})")
        else:
            table.add_row("Modelo", info.model or "?")
        table.add_row("Android", info.android_version or "?")
        if info.os_variant:
            table.add_row(info.os_variant, info.os_version or "?")
        table.add_row("Device ID", info.device_id)
        table.add_row("Packages", str(info.total_packages))

        self.console.print(table)
        self.console.print()

    def show_scan_summary(self, result: ScanResult):
        """Resumo do que foi detectado."""
        table = Table(title="🔍 Resultado do Scan", box=box.ROUNDED)
        table.add_column("Categoria", style="bold")
        table.add_column("Quantidade", justify="right")
        table.add_column("Descrição", style="dim")

        descriptions = {
            "ads": "Serviços de anúncios e telemetria",
            "tracking": "Trackers e coletores de dados",
            "bloatware": "Apps pré-instalados desnecessários",
            "google": "Apps do Google (opcional)",
            "thirdparty": "Apps de terceiros pré-instalados",
        }

        for cat in ["ads", "tracking", "bloatware", "google", "thirdparty"]:
            pkgs = result.detected.get(cat, [])
            count_str = f"[{CATEGORY_COLORS[cat]}]{len(pkgs)}[/{CATEGORY_COLORS[cat]}]"
            table.add_row(
                CATEGORY_LABELS[cat],
                count_str,
                descriptions.get(cat, ""),
            )

        table.add_section()
        table.add_row(
            "[bold]TOTAL[/bold]",
            f"[bold green]{result.total_detected()}[/bold green]",
            f"[dim]de {result.installed_count} packages instalados[/dim]",
        )

        self.console.print(table)

        if result.protected:
            self.console.print(
                f"\n[yellow]⚠ {len(result.protected)} packages críticos foram protegidos "
                f"e não estão listados[/yellow]"
            )

    def select_categories(self, scan_result: ScanResult) -> List[Package]:
        """Menu interativo de seleção."""
        self.console.print("\n[bold cyan]Escolha o que remover:[/bold cyan]\n")

        ads = scan_result.detected.get("ads", [])
        tracking = scan_result.detected.get("tracking", [])
        bloatware = scan_result.detected.get("bloatware", [])
        google = scan_result.detected.get("google", [])
        thirdparty = scan_result.detected.get("thirdparty", [])

        options = [
            f"1) 🚫 [red]Só Anúncios[/red] ({len(ads)} packages) - [green]RECOMENDADO[/green]",
            f"2) 👁️  Anúncios + Tracking ({len(ads) + len(tracking)} packages)",
            f"3) 🗑️  Anúncios + Tracking + Bloatware ({len(ads) + len(tracking) + len(bloatware)} packages)",
            f"4) 💣 [bold]TUDO[/bold] ({sum(len(p) for p in scan_result.detected.values())} packages)",
            f"5) 🎯 Personalizado",
            f"0) ❌ Cancelar",
        ]
        for opt in options:
            self.console.print(f"  {opt}")

        choice = Prompt.ask(
            "\n[bold]Escolha[/bold]",
            choices=["0", "1", "2", "3", "4", "5"],
            default="1",
        )

        selected = []
        if choice == "1":
            selected = ads
        elif choice == "2":
            selected = ads + tracking
        elif choice == "3":
            selected = ads + tracking + bloatware
        elif choice == "4":
            selected = ads + tracking + bloatware + google + thirdparty
        elif choice == "5":
            if Confirm.ask(f"Incluir Anúncios ({len(ads)})?", default=True):
                selected.extend(ads)
            if Confirm.ask(f"Incluir Tracking ({len(tracking)})?", default=True):
                selected.extend(tracking)
            if Confirm.ask(f"Incluir Bloatware ({len(bloatware)})?", default=True):
                selected.extend(bloatware)
            if Confirm.ask(f"Incluir Google ({len(google)})?", default=False):
                selected.extend(google)
            if Confirm.ask(f"Incluir Terceiros ({len(thirdparty)})?", default=False):
                selected.extend(thirdparty)

        return selected

    def confirm_removal(self, packages: List[Package]) -> bool:
        """Confirma remoção mostrando lista."""
        self.console.print(f"\n[bold yellow]Serão processados {len(packages)} packages:[/bold yellow]\n")

        # Mostrar em tabela agrupada por categoria
        table = Table(box=box.SIMPLE)
        table.add_column("Categoria", style="cyan")
        table.add_column("Package", style="white")
        table.add_column("Descrição", style="dim")

        for pkg in packages:
            table.add_row(
                CATEGORY_LABELS.get(pkg.category, pkg.category),
                pkg.package_id,
                pkg.description or pkg.name,
            )

        self.console.print(table)
        self.console.print()

        return Confirm.ask(
            "[bold red]Confirmar remoção?[/bold red]", default=False
        )

    # ─── Progress bar ─────────────────────────────────────

    def start_removal_progress(self, total: int):
        self._progress = Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TextColumn("({task.completed}/{task.total})"),
            TimeElapsedColumn(),
            console=self.console,
        )
        self._progress.start()
        self._progress_task = self._progress.add_task("Removendo...", total=total)

    def update_progress(self, current: int, package_id: str):
        if self._progress and self._progress_task is not None:
            self._progress.update(
                self._progress_task,
                completed=current,
                description=f"Processando: {package_id[:40]}",
            )

    def finish_progress(self):
        if self._progress:
            self._progress.stop()
            self._progress = None
            self._progress_task = None

    def show_removal_summary(self, result: RemovalResult):
        """Mostra resumo do processo de remoção."""
        table = Table(title="✨ Resumo Final", box=box.DOUBLE_EDGE)
        table.add_column("Status", style="bold")
        table.add_column("Quantidade", justify="right")

        table.add_row("[green]✓ Removidos[/green]", str(len(result.removed)))
        table.add_row("[yellow]⊘ Desativados[/yellow]", str(len(result.disabled)))
        table.add_row("[red]✗ Falhados[/red]", str(len(result.failed)))
        table.add_section()
        table.add_row(
            "[bold]Total processado[/bold]",
            f"[bold]{result.total}[/bold]",
        )
        table.add_row(
            "[bold green]Taxa de sucesso[/bold green]",
            f"[bold green]{(result.success_count() / result.total * 100):.1f}%[/bold green]"
            if result.total > 0
            else "0%",
        )

        self.console.print()
        self.console.print(table)

        if result.backup_file:
            self.console.print(f"\n[dim]💾 Backup: {result.backup_file}[/dim]")
            self.console.print(
                "[dim]   Para restaurar: python debloater.py --restore[/dim]"
            )

    def show_manual_recommendations(self, device_info: DeviceInfo):
        """Recomendações manuais adicionais baseadas na marca."""
        brand = device_info.brand

        recommendations = {
            "xiaomi": [
                "Configurações → Senhas e Segurança → Privacidade → Serviços de anúncios → DESATIVAR",
                "Papel de parede → Carrossel → OFF (desativa Glance ads)",
                "Segurança → ⚙️ → Receber recomendações → OFF",
                "Descargas → ⚙️ → Receber recomendações → OFF",
                "Cleaner → ⚙️ → Receber recomendações → OFF",
                "Gerenciador de Arquivos → ⚙️ → Sobre → Receber recomendações → OFF",
            ],
            "samsung": [
                "Configurações → Google → Anúncios → Optar por não receber personalização",
                "Configurações → Notificações → Notificações do sistema → OFF",
                "Samsung Members → ⚙️ → Notificações → OFF",
                "Bixby → ⚙️ → Desativar completamente se não usa",
            ],
            "motorola": [
                "Configurações → Google → Anúncios → Desativar personalização",
                "Configurações → Motorola → Motorola privacy → Desativar coleta",
            ],
            "realme": [
                "Configurações → Adicional → Recomendações → OFF",
                "Hot Apps/Games → Desativar em cada widget",
            ],
            "oppo": [
                "Configurações → Adicional → Recomendações → OFF",
                "Segurança → ⚙️ → Notificações → OFF",
            ],
        }

        recs = recommendations.get(brand, [])
        if not recs:
            recs = [
                "Configurações → Google → Anúncios → Optar por não receber personalização",
                "Revise notificações de apps do sistema",
            ]

        panel_content = "\n".join(f"• {r}" for r in recs)
        panel_content += "\n\n[bold green]Reinicie o telefone para aplicar todas as mudanças![/bold green]"

        self.console.print(
            Panel(
                panel_content,
                title="📋 Passos Manuais Recomendados",
                border_style="cyan",
                padding=(1, 2),
            )
        )
