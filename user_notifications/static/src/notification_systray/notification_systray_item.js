import { Component } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class NotificationSystrayItem extends Component {
    static template = "user_notifications.NotificationSystrayItem";
    static props = {};

    setup() {
        this.action = useService("action");
    }

    onClick() {
        this.action.doAction("user_notifications.mail_notification_action");
    }
}

registry
    .category("systray")
    .add("user_notifications.NotificationSystrayItem", { Component: NotificationSystrayItem }, { sequence: 26 });
