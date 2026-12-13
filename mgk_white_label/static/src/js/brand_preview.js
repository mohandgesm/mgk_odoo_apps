/** @odoo-module **/

import { registry } from "@web/core/registry";
import { standardWidgetProps } from "@web/views/widgets/standard_widget_props";

import { Component } from "@odoo/owl";

/** Scripts whose letters join: the wave moves whole words there (see res_company.py). */
const JOINING_SCRIPT_RE = /[؀-ࣿﭐ-﷿ﹰ-﻿]/;
const COLOR_RE = /^#[0-9a-fA-F]{6}$/;

/**
 * Live preview of the brand in Settings: "Powered by <brand>", drawn with the
 * same classes as the real pages, so what the administrator sees while picking
 * an animation is what visitors will get. It follows the unsaved values.
 */
export class BrandPreview extends Component {
    static template = "mgk_white_label.BrandPreview";
    static props = { ...standardWidgetProps };

    get data() {
        return this.props.record.data;
    }

    get label() {
        return (this.data.wl_brand_name || "").trim() || this.data.company_name || "";
    }

    get animation() {
        return this.data.wl_brand_animation || "none";
    }

    get chunks() {
        const label = this.label;
        if (NO_LETTER_SPLIT_RE.test(label)) {
            return label.split(/(\s+)/).filter(Boolean);
        }
        return [...label];
    }

    get style() {
        const style = [`--wl-len: ${Math.max(this.label.length, 1)}`];
        const color = this.data.wl_brand_color;
        if (color && COLOR_RE.test(color)) {
            style.push(`--wl-color: ${color}`);
        }
        return style.join("; ");
    }

    /** Changing any value restarts the animation, so the new one is seen from its start. */
    get renderKey() {
        return [this.label, this.animation, this.data.wl_brand_color].join("|");
    }
}

registry.category("view_widgets").add("wl_brand_preview", { component: BrandPreview });
