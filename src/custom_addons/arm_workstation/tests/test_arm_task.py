from odoo.tests import tagged, TransactionCase


@tagged('post_install', '-at_install', 'arm_workstation_tests')
class TestArmTask(TransactionCase):

    def setUp(self):
        super(TestArmTask, self).setUp()
        self.ArmTask = self.env['arm.task']
        self.ArmTaskScrapWizard = self.env['arm.task.scrap.wizard']
        self.test_task = self.ArmTask.create({
            'name': 'Тестовое задание',
            'state': 'ready',
        })

    def test_task_creation(self):
        """Тест создания задания"""
        self.assertEqual(self.test_task.name, 'Тестовое задание')
        self.assertEqual(self.test_task.state, 'ready')
        self.assertTrue(self.test_task.id)

    def test_action_take(self):
        """Тест взятия задания в работу"""
        self.test_task.action_take()
        self.assertEqual(self.test_task.state, 'progress')
        self.assertEqual(self.test_task.user_id, self.env.user)
        self.assertIsNotNone(self.test_task.date_start)

    def test_action_done(self):
        """Тест завершения задания"""
        self.test_task.action_take()
        self.test_task.action_done()

        self.assertEqual(self.test_task.state, 'done')
        self.assertIsNotNone(self.test_task.date_end)

    def test_action_scrap(self):
        """Тест браковки задания и создания переделки"""
        task_count_before = self.ArmTask.search_count([])

        self.test_task.action_take()

        wizard = self.ArmTaskScrapWizard.with_context(default_task_id=self.test_task.id).create({
            'reason': 'Тестовая причина брака'
        })
        wizard.action_confirm_scrap()

        self.assertEqual(self.test_task.state, 'scrap')
        self.assertIsNotNone(self.test_task.date_end)
        self.assertEqual(self.test_task.scrap_reason, 'Тестовая причина брака')

        task_count_after = self.ArmTask.search_count([])
        self.assertEqual(task_count_after, task_count_before + 1)

        new_task = self.ArmTask.search([('name', 'ilike', 'ПЕРЕДЕЛКА')], limit=1)
        self.assertTrue(new_task)
        self.assertEqual(new_task.state, 'ready')
        self.assertIn('ПЕРЕДЕЛКА', new_task.name)

    def test_action_scrap_from_ready_state(self):
        """Тест браковки задания из состояния ready"""
        task = self.ArmTask.create({
            'name': 'Задание для брака из ready',
            'state': 'ready',
        })

        task_count_before = self.ArmTask.search_count([])

        wizard = self.ArmTaskScrapWizard.with_context(default_task_id=task.id).create({
            'reason': 'Брак из состояния ready'
        })
        wizard.action_confirm_scrap()

        task_count_after = self.ArmTask.search_count([])
        self.assertEqual(task_count_after, task_count_before + 1)
        self.assertEqual(task.state, 'scrap')
        self.assertEqual(task.scrap_reason, 'Брак из состояния ready')

    def test_state_flow(self):
        """Тест корректного workflow состояний"""
        task = self.ArmTask.create({'name': 'Flow test', 'state': 'ready'})

        task.action_take()
        self.assertEqual(task.state, 'progress')

        task.action_done()
        self.assertEqual(task.state, 'done')

        initial_state = task.state
        task.action_take()
        self.assertEqual(task.state, initial_state)
