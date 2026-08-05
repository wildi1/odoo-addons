import { Thread } from "@mail/core/common/thread_model";

import { patch } from "@web/core/utils/patch";

patch(Thread.prototype, {
    setup() {
        super.setup();
        /** Whether messages of all sub-tasks (recursive) are merged into this task's chatter. */
        this.includeSubtaskMessages = false;
    },

    get rpcParams() {
        const params = super.rpcParams;
        if (this.model === "project.task" && this.includeSubtaskMessages) {
            return { ...params, include_subtasks: true };
        }
        return params;
    },

    /** Reload messages from scratch, e.g. after toggling includeSubtaskMessages. */
    async reloadMessages() {
        this.isLoaded = false;
        this.loadOlder = false;
        this.loadNewer = false;
        this.messages = await this.fetchMessages();
    },
});
