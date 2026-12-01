"""Dashboard EcoWaste: KPIs accessibles uniquement aux administrateurs Odoo."""

from datetime import datetime, time

from dateutil.relativedelta import relativedelta
from odoo import api, fields, models
from odoo.exceptions import AccessError


class StockScrapDashboard(models.Model):
    _inherit = "stock.scrap"

    @api.model
    def get_ecowaste_dashboard_data(self):
        """Retourne les statistiques uniquement aux administrateurs.

        Le menu est restreint dans le XML, mais la methode publique RPC
        doit egalement verifier explicitement le groupe autorise.
        """
        if not self.env.user.has_group("base.group_system"):
            raise AccessError(
                "Seul un administrateur peut consulter "
                "le tableau de bord EcoWaste Textile."
            )

        # Conserver les ACL et les regles d'enregistrement Odoo : pas de sudo().
        Scrap = self.env["stock.scrap"]
        closed = [("treatment_status", "in", ["validated", "completed"])]

        kpis = {
            "total": Scrap.search_count([]),
            "reuse": Scrap.search_count(
                closed + [("final_treatment", "=", "reuse")]
            ),
            "recycle": Scrap.search_count(
                closed + [("final_treatment", "=", "recycle")]
            ),
            "disposal": Scrap.search_count(
                closed + [("final_treatment", "=", "disposal")]
            ),
            "pending": Scrap.search_count(
                [("treatment_status", "=", "pending")]
            ),
        }

        materials = [
            {
                "label": label,
                "count": Scrap.search_count(
                    [("textile_material", "=", value)]
                ),
            }
            for value, label in [
                ("cotton", "Coton"),
                ("polyester", "Polyester"),
                ("mixed", "Mélange"),
            ]
        ]

        today = fields.Date.context_today(self)
        first_month = today.replace(day=1)
        months = []
        french_months = [
            "Janv.", "Févr.", "Mars", "Avr.", "Mai", "Juin",
            "Juil.", "Août", "Sept.", "Oct.", "Nov.", "Déc.",
        ]
        for offset in range(5, -1, -1):
            start = first_month - relativedelta(months=offset)
            end = start + relativedelta(months=1)
            months.append({
                "label": f"{french_months[start.month - 1]} {start.year}",
                "count": Scrap.search_count([
                    ("create_date", ">=", datetime.combine(start, time.min)),
                    ("create_date", "<", datetime.combine(end, time.min)),
                ]),
            })

        material_labels = dict(Scrap._fields["textile_material"].selection)
        quality_labels = dict(Scrap._fields["textile_quality"].selection)
        treatment_labels = {
            "reuse": "Réutilisation",
            "recycle": "Recyclage",
            "disposal": "Élimination",
        }
        status_labels = {
            "pending": "À examiner",
            "validated": "Validé",
            "completed": "Réalisé",
        }

        latest = []
        for scrap in Scrap.search(
            [], order="create_date desc, id desc", limit=3
        ):
            latest.append({
                "id": scrap.id,
                "name": scrap.name or f"Rebut {scrap.id}",
                "material": material_labels.get(
                    scrap.textile_material, "Non renseignée"
                ),
                "quality": quality_labels.get(
                    scrap.textile_quality, "Non renseignée"
                ),
                "treatment": (
                    treatment_labels.get(scrap.final_treatment, "Non décidé")
                    if scrap.treatment_status != "pending"
                    else "À examiner"
                ),
                "status": status_labels.get(
                    scrap.treatment_status, "Inconnu"
                ),
            })

        return {
            "kpis": kpis,
            "materials": materials,
            "months": months,
            "latest": latest,
        }
