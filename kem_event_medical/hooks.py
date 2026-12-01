"""Demo-branch only: remove Odoo's own demo records after installation.

Odoo.sh always loads demonstration data when it creates a development database.
This hook runs after our demo data has been loaded and deletes the noisy
standard demo records (Abigail Peterson, Azure Interior, demo products, etc.),
while keeping:
  - records created by this module (identified by their ir.model.data xmlids),
  - the company and its partner, root/admin users and their partners.

Every deletion is wrapped in try/except so a version-specific constraint can
never break the module installation.
"""
import logging

_logger = logging.getLogger(__name__)


def _protected_ids(env):
    protected = {}
    xmlids = env['ir.model.data'].sudo().search([('module', '=', 'kem_event_medical')])
    for data in xmlids:
        protected.setdefault(data.model, set()).add(data.res_id)
    for xmlid in ('base.main_company', 'base.main_partner', 'base.public_partner',
                  'base.partner_root', 'base.user_root', 'base.user_admin',
                  'base.partner_admin'):
        record = env.ref(xmlid, raise_if_not_found=False)
        if record:
            protected.setdefault(record._name, set()).add(record.id)
    return protected


def _publish_service_products(env):
    """Make our service products visible on the website / shop."""
    category = env.ref('kem_event_medical.product_category_kem_services', raise_if_not_found=False)
    if not category:
        return
    try:
        products = env['product.product'].sudo().search([('categ_id', '=', category.id)])
        templates = products.mapped('product_tmpl_id')
        if templates and 'is_published' in templates._fields:
            templates.write({'is_published': True})
            _logger.info('Published %s Event Medical service products', len(templates))
    except Exception as exc:  # pragma: no cover - version specific
        _logger.warning('Could not publish service products: %s', exc)


def remove_odoo_demo_data(env):
    # Odoo 19 calls post_init hooks with the environment as their only
    # argument (older versions passed (cr, registry)).
    _publish_service_products(env)
    # Only act on databases where our demo data was actually loaded.
    if not env.ref('kem_event_medical.employee_paramedic', raise_if_not_found=False):
        return

    protected = _protected_ids(env)
    # Child-first order avoids foreign key failures.
    models = [
        'account.move', 'sale.order', 'crm.lead', 'hr.expense',
        'project.task', 'project.project',
        'maintenance.request', 'maintenance.equipment',
        'fleet.vehicle', 'fleet.vehicle.model', 'fleet.vehicle.model.brand',
        'stock.quant', 'product.product', 'product.template',
        'hr.employee', 'hr.department', 'hr.job',
        'res.partner',
    ]
    for model in models:
        if model not in env:
            continue
        try:
            data = env['ir.model.data'].sudo().search([
                ('model', '=', model), ('module', '!=', 'kem_event_medical')
            ])
            ids = [d.res_id for d in data
                   if d.res_id not in protected.get(model, set())]
            records = env[model].sudo().browse(ids).exists()
            if records:
                records.with_context(force_delete=True).unlink()
                _logger.info('Demo cleanup: removed %s %s records', len(records), model)
        except Exception as exc:  # pragma: no cover - version specific
            _logger.warning('Demo cleanup skipped %s: %s', model, exc)
