export const TASKS = [
 ['task1', 1, 'Metadata Extraction and Normalization', '/r2rml-to-tr/metadata-extraction/', false],
 ['task2', 1, 'Entity Preservation Analysis', '/r2rml-to-tr/entitiy-preservation-analysis/', true],
 ['task3', 1, 'Transformation Rule Generation', '/r2rml-to-tr/tr-gen/', true],
 ['task1_2', 2, 'Trigger Planning', '/tr-to-after-trigger/trigger-planning/', true],
 ['task2_2', 2, 'Trigger Synthesis', '/tr-to-after-trigger/trigger-synthesis/', true],
 ['task3_2', 2, 'Trigger Static Verification', '/tr-to-after-trigger/trigger-static-verification/', false],
 ['task1_3', 3, 'Test Generation', '/trigger-validation/test-generation/', false],
 ['task2_3', 3, 'Runtime Validation', '/trigger-validation/runtime-validation/', false],
 ['task3_3', 3, 'Automatic Diagnosis and Repair', '/trigger-validation/automatic-diagnosis-repair/', false],
].map(([id, group, name, endpoint, hitl], index) => ({ id, group, name, endpoint, hitl, stage: index + 1 }));
export const TASK_ORDER = TASKS.map(t => t.id);
export const DEFAULT_WORKFLOW = { title: 'Workflow Transformation', agents:
 ['Transformation Rule Generation', 'AFTER Trigger Generation', 'Trigger Validation and Repair'].map((name,index) => ({
   id: 'stage-' + (index+1), name: 'Stage ' + (index+1) + ' · ' + name,
   tasks: [...(index === 0 ? [{id:'upload', name:'Send Files', stage:0}] : []), ...TASKS.filter(t=>t.group===index+1)]
 })) };
