import { patch } from "@web/core/utils/patch";
import { KanbanRenderer } from "@web/views/kanban/kanban_renderer";

// Moving a task card (stage, or reordering within a stage) shifts the predicted end
// date of every other task in the same project's hours-forecast queue, not just the
// dragged one. The kanban model only refreshes the moved record after a drop, so the
// other cards would keep showing stale predicted end dates until a manual reload.
// Force a full reload of the view after any drop on the project.task kanban.
const RELOAD_ON_MOVE_MODELS = new Set(["project.task"]);

patch(KanbanRenderer.prototype, {
    async sortRecordDrop(dataRecordId, dataGroupId, params) {
        const shouldReload = RELOAD_ON_MOVE_MODELS.has(this.props.list.resModel);
        await super.sortRecordDrop(dataRecordId, dataGroupId, params);
        if (shouldReload) {
            await this.env.model.load();
        }
    },
});
