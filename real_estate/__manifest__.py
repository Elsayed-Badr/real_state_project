# -*- coding: utf-8 -*-
{
    'name': "real_estate",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "Elsayed Badr",
    'website': "https://www.yourcompany.com",
    'assets': {
        'web.assets_frontend': [
            'real_estate/static/src/css/portal.css',
        ],
        
    },

        'external_dependencies': {
        'python': ['xlsxwriter'],  # or 'openpyxl'
    }, 


    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '17.0.1.0.0',
    'license': 'LGPL-3',

    # any module necessary for this one to work correctly
    'depends': ['base','crm','mail','website','portal','base_automation','sale','account'],

    # always loaded
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/mail_template_data.xml',
        'data/website_menu_data.xml',
        'data/lease_automation.xml',
        'data/ir_cron.xml',
        'wizard/maintenance_wizard_view.xml',
        'wizard/payment_wizard.xml',
        'wizard/maintenance_bulkview.xml',
        'wizard/lease_bulk_wizard.xml',
        'wizard/lease_report_wizard.xml',
        'report_methods/property_report_template.xml',
        'report_methods/report.xml',
        'report_methods/tenant_report_template.xml',
        'report_methods/lease_report_template.xml',
        'report_methods/sale_report_inherit.xml',
        'report_methods/invoice_report_inherit.xml',
        'views/tenant_templates.xml',
        'views/property_templates.xml',
        'views/portal_payment.xml',
        'views/portal_maintenance.xml',
        'views/portal_templates.xml',
        'views/views.xml',
        'views/templates.xml',
        'views/property_views.xml',
        'views/tenant.xml',
        'views/crm_lead_custom.xml',
        'views/lease.xml',
        'data/lease_sequence.xml',
        'data/payment_sequence.xml',
        'views/contact_add_feild.xml',
        'views/maintenance_request.xml',
        'views/payment_method.xml',
        'views/lease_payment.xml',
        # 'data/lease_sequence.xml',
        'data/payment_method_data.xml',
        'views/menu.xml',
    ],

    'appliction':True,
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}

