import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";
import { Component } from "@odoo/owl";

export class HoursStepperField extends Component {
    static template = "project_task_hours.HoursStepperField";
    static props = { ...standardFieldProps };

    get value() {
        return this.props.record.data[this.props.name] || 0;
    }

    increment() {
        this.setValue(this.value + 1);
    }

    decrement() {
        this.setValue(Math.max(0, this.value - 1));
    }

    onInputChange(ev) {
        const parsed = parseFloat(ev.target.value);
        this.setValue(Number.isNaN(parsed) ? 0 : Math.max(0, parsed));
    }

    setValue(value) {
        this.props.record.update({ [this.props.name]: value });
    }
}

registry.category("fields").add("hours_stepper", {
    component: HoursStepperField,
    supportedTypes: ["float"],
});
