"""Management dashboard with live counts from the connected applications."""
from odoo import api, fields, models


class KemDashboard(models.TransientModel):
    _name = 'kem.dashboard'
    _description = 'Event Medical Management Dashboard'

    bookings_total = fields.Integer('Total Bookings', compute='_compute_values')
    confirmed_bookings = fields.Integer('Confirmed Bookings', compute='_compute_values')
    completed_bookings = fields.Integer('Completed Events', compute='_compute_values')
    upcoming_deployments = fields.Integer('Upcoming Deployments', compute='_compute_values')
    open_jobs = fields.Integer('Open Operational Jobs', compute='_compute_values')
    vehicles_available = fields.Integer('Available Vehicles', compute='_compute_values')
    vehicles_on_duty = fields.Integer('Vehicles On Duty', compute='_compute_values')
    vehicles_maintenance = fields.Integer('Vehicles in Maintenance', compute='_compute_values')
    stock_alerts = fields.Integer('Low Stock Alerts', compute='_compute_values')
    invoices_open = fields.Integer('Open Customer Invoices', compute='_compute_values')
    revenue_invoiced = fields.Monetary('Total Invoiced', compute='_compute_values')
    expenses_total = fields.Monetary('Recorded Expenses', compute='_compute_values')

    confirmed_pct = fields.Float('Confirmed %', compute='_compute_values')
    completed_pct = fields.Float('Completed %', compute='_compute_values')
    ready_pct = fields.Float('Ready %', compute='_compute_values')
    paid_pct = fields.Float('Paid %', compute='_compute_values')

    currency_id = fields.Many2one('res.currency', related='company_id.currency_id', readonly=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    @api.depends('company_id')
    def _compute_values(self):
        Booking = self.env['kem.event.booking']
        Job = self.env['kem.operational.job']
        Vehicle = self.env['fleet.vehicle']
        Move = self.env['account.move']
        Expense = self.env['hr.expense']
        total_bookings = Booking.search_count([])
        all_invoices = Move.search([('move_type', '=', 'out_invoice')])
        for dash in self:
            dash.bookings_total = total_bookings
            dash.confirmed_bookings = Booking.search_count([('state', '=', 'confirmed')])
            dash.completed_bookings = Booking.search_count([('state', '=', 'completed')])
            dash.upcoming_deployments = Booking.search_count([
                ('state', 'in', ('confirmed', 'planning', 'ready', 'in_progress'))
            ])
            dash.open_jobs = Job.search_count([('state', 'not in', ('completed', 'cancelled'))])
            state_field = 'state_id' if 'state_id' in Vehicle._fields else (
                'status_id' if 'status_id' in Vehicle._fields else False)
            if state_field:
                dash.vehicles_available = Vehicle.search_count([(state_field + '.name', '=', 'Available')])
                dash.vehicles_on_duty = Vehicle.search_count([(state_field + '.name', '=', 'On Duty')])
                dash.vehicles_maintenance = Vehicle.search_count([(state_field + '.name', '=', 'Maintenance')])
            else:
                dash.vehicles_available = Vehicle.search_count([])
                dash.vehicles_on_duty = 0
                dash.vehicles_maintenance = 0
            dash.stock_alerts = sum(
                1 for quant in self.env['stock.quant'].search([])
                if quant.product_id.qty_available <= (quant.product_id.reordering_min_qty or 0)
            )
            open_invoices = all_invoices.filtered(lambda m: m.state in ('draft', 'posted'))
            dash.invoices_open = len(open_invoices.filtered(lambda m: m.amount_residual > 0))
            dash.revenue_invoiced = sum(all_invoices.mapped('amount_total'))
            dash.expenses_total = sum(Expense.search([('state', 'in', ('posted', 'done'))]).mapped('total_amount'))

            base = total_bookings or 1
            dash.confirmed_pct = round(dash.confirmed_bookings / base * 100, 1)
            dash.completed_pct = round(dash.completed_bookings / base * 100, 1)
            dash.ready_pct = round(
                Booking.search_count([('state', 'in', ('ready', 'in_progress'))]) / base * 100, 1)
            inv_base = len(all_invoices) or 1
            dash.paid_pct = round(
                len(all_invoices.filtered(lambda m: m.state == 'paid')) / inv_base * 100, 1)
