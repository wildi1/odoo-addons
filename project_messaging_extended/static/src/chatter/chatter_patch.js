import { Chatter } from "@mail/chatter/web_portal/chatter";

import { _t } from "@web/core/l10n/translation";
import { browser } from "@web/core/browser/browser";
import { patch } from "@web/core/utils/patch";

const INCLUDE_SUBTASK_MESSAGES_KEY = "project_messaging_extended.include_subtask_messages";

patch(Chatter.prototype, {
    get subtaskMessagesLabel() {
        return this.state.thread?.includeSubtaskMessages
            ? _t("Hide Sub-tasks Messages")
            : _t("Show Sub-tasks Messages");
    },

    changeThread(threadModel, threadId) {
        super.changeThread(...arguments);
        if (this.state.thread?.model === "project.task") {
            this.state.thread.includeSubtaskMessages =
                browser.localStorage.getItem(INCLUDE_SUBTASK_MESSAGES_KEY) === "true";
        }
    },

    async toggleSubtaskMessages() {
        const thread = this.state.thread;
        thread.includeSubtaskMessages = !thread.includeSubtaskMessages;
        browser.localStorage.setItem(INCLUDE_SUBTASK_MESSAGES_KEY, thread.includeSubtaskMessages);
        await thread.reloadMessages();
    },
});
