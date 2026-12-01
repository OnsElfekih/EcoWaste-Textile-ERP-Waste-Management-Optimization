/** @odoo-module **/
import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class EcoWasteDashboard extends Component {
    static template = "ecowaste_textile.Dashboard";

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = useState({
            loading: true,
            kpis: { total: 0, reuse: 0, recycle: 0, disposal: 0, pending: 0 },
            materials: [], months: [], latest: [],
        });
        onWillStart(() => this.loadData());
    }

    async loadData() {
        this.state.loading = true;
        try {
            const data = await this.orm.call("stock.scrap", "get_ecowaste_dashboard_data", []);
            Object.assign(this.state, data);
        } finally {
            this.state.loading = false;
        }
    }

    get totalCategories() {
        const k = this.state.kpis;
        return k.reuse + k.recycle + k.disposal + k.pending;
    }

    get distribution() {
        const k = this.state.kpis;
        const total = this.totalCategories || 1;
        return [
            { name: "Réutilisation", count: k.reuse, pct: (100 * k.reuse / total).toFixed(1), color: "#2f986e" },
            { name: "Recyclage", count: k.recycle, pct: (100 * k.recycle / total).toFixed(1), color: "#3585c6" },
            { name: "Élimination", count: k.disposal, pct: (100 * k.disposal / total).toFixed(1), color: "#e5984a" },
            { name: "À examiner", count: k.pending, pct: (100 * k.pending / total).toFixed(1), color: "#38a69f" },
        ];
    }

    get donutStyle() {
        const d = this.distribution;
        let position = 0;
        const ranges = d.map((x) => {
            const next = position + Number(x.pct);
            const range = `${x.color} ${position}% ${next}%`;
            position = next;
            return range;
        });
        if (!this.totalCategories) {
            return "background: #e5eaf0";
        }
        return `background: conic-gradient(${ranges.join(", ")})`;
    }

    get materialBars() {
        const max = Math.max(1, ...this.state.materials.map((x) => x.count));
        return this.state.materials.map((x, index) => ({
            ...x,
            height: `${(x.count / max) * 100}%`,
            color: ["#2f986e", "#3585c6", "#38a69f"][index],
        }));
    }

    get linePoints() {
        const months = this.state.months;
        if (!months.length) return [];
        const max = Math.max(1, ...months.map((x) => x.count));
        const step = months.length > 1 ? 440 / (months.length - 1) : 0;
        return months.map((m, i) => ({
            ...m,
            x: 30 + i * step,
            y: 160 - (m.count / max) * 120,
        }));
    }

    get linePath() {
        return this.linePoints.map((p, i) => `${i ? "L" : "M"} ${p.x} ${p.y}`).join(" ");
    }

    openScraps() {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Rebuts textiles",
            res_model: "stock.scrap",
            views: [[false, "tree"], [false, "form"]],
            target: "current",
        });
    }

    openScrap(id) {
        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "stock.scrap",
            res_id: id,
            views: [[false, "form"]],
            target: "current",
        });
    }
}
registry.category("actions").add("ecowaste_textile.dashboard", EcoWasteDashboard);
