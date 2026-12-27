import io
from datetime import date, datetime

import xlsxwriter

from odoo import http
from odoo.http import request, content_disposition


class RealEstateController(http.Controller):

    @http.route(
        '/real_estate/property/excel_export/<int:property_id>',
        type='http',
        auth='user'
    )
    def property_excel_export(self, property_id, **kwargs):

        property_obj = request.env['real_estate.property'].browse(property_id)

        if not property_obj.exists():
            return request.not_found()

        # Create Excel file in memory
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})

        worksheet = workbook.add_worksheet('Property Report')

        # ==========================================
        # COLOR PALETTE
        # ==========================================

        navy = '#17365D'
        blue = '#2F75B5'
        light_blue = '#D9EAF7'
        lighter_blue = '#F2F6FA'
        white = '#FFFFFF'
        dark_gray = '#404040'
        border_color = '#D6DEE8'
        green_bg = '#E2F0D9'
        green_text = '#38761D'
        red_bg = '#FCE4D6'
        red_text = '#C00000'

        # ==========================================
        # WORKBOOK FORMATS
        # ==========================================

        title_format = workbook.add_format({
            'bold': True,
            'font_size': 20,
            'font_color': white,
            'bg_color': navy,
            'align': 'left',
            'valign': 'vcenter',
            'font_name': 'Aptos',
        })

        subtitle_format = workbook.add_format({
            'font_size': 12,
            'font_color': navy,
            'bg_color': light_blue,
            'align': 'left',
            'valign': 'vcenter',
            'font_name': 'Aptos',
        })

        section_format = workbook.add_format({
            'bold': True,
            'font_size': 11,
            'font_color': white,
            'bg_color': blue,
            'align': 'left',
            'valign': 'vcenter',
            'border': 0,
            'font_name': 'Aptos',
        })

        label_format = workbook.add_format({
            'bold': True,
            'font_color': navy,
            'bg_color': lighter_blue,
            'border': 1,
            'border_color': border_color,
            'valign': 'vcenter',
            'font_name': 'Aptos',
        })

        data_format = workbook.add_format({
            'font_color': dark_gray,
            'bg_color': white,
            'border': 1,
            'border_color': border_color,
            'valign': 'vcenter',
            'font_name': 'Aptos',
        })

        number_format = workbook.add_format({
            'num_format': '#,##0.##',
            'font_color': dark_gray,
            'border': 1,
            'border_color': border_color,
            'valign': 'vcenter',
        })

        currency_format = workbook.add_format({
            'num_format': '$#,##0.00',
            'font_color': navy,
            'bold': True,
            'border': 1,
            'border_color': border_color,
            'valign': 'vcenter',
        })

        date_format = workbook.add_format({
            'num_format': 'dd mmm yyyy',
            'font_color': dark_gray,
            'border': 1,
            'border_color': border_color,
            'align': 'center',
            'valign': 'vcenter',
        })

        table_header_format = workbook.add_format({
            'bold': True,
            'font_color': white,
            'bg_color': navy,
            'border': 1,
            'border_color': white,
            'align': 'center',
            'valign': 'vcenter',
            'text_wrap': True,
        })

        table_text_format = workbook.add_format({
            'font_color': dark_gray,
            'border': 1,
            'border_color': border_color,
            'valign': 'vcenter',
        })

        table_alt_format = workbook.add_format({
            'font_color': dark_gray,
            'bg_color': lighter_blue,
            'border': 1,
            'border_color': border_color,
            'valign': 'vcenter',
        })

        table_currency_format = workbook.add_format({
            'num_format': '$#,##0.00',
            'font_color': navy,
            'border': 1,
            'border_color': border_color,
            'align': 'right',
            'valign': 'vcenter',
        })

        table_currency_alt_format = workbook.add_format({
            'num_format': '$#,##0.00',
            'font_color': navy,
            'bg_color': lighter_blue,
            'border': 1,
            'border_color': border_color,
            'align': 'right',
            'valign': 'vcenter',
        })

        table_date_format = workbook.add_format({
            'num_format': 'dd mmm yyyy',
            'font_color': dark_gray,
            'border': 1,
            'border_color': border_color,
            'align': 'center',
            'valign': 'vcenter',
        })

        table_date_alt_format = workbook.add_format({
            'num_format': 'dd mmm yyyy',
            'font_color': dark_gray,
            'bg_color': lighter_blue,
            'border': 1,
            'border_color': border_color,
            'align': 'center',
            'valign': 'vcenter',
        })

        available_format = workbook.add_format({
            'bold': True,
            'font_color': green_text,
            'bg_color': green_bg,
            'border': 1,
            'border_color': border_color,
            'align': 'center',
        })

        occupied_format = workbook.add_format({
            'bold': True,
            'font_color': red_text,
            'bg_color': red_bg,
            'border': 1,
            'border_color': border_color,
            'align': 'center',
        })

        no_data_format = workbook.add_format({
            'italic': True,
            'font_color': '#808080',
            'align': 'center',
            'valign': 'vcenter',
            'border': 1,
            'border_color': border_color,
        })

        # ==========================================
        # WORKSHEET SETTINGS
        # ==========================================

        worksheet.hide_gridlines(2)
        worksheet.set_zoom(90)
        worksheet.set_tab_color(blue)

        worksheet.set_column('A:A', 25)
        worksheet.set_column('B:B', 21)
        worksheet.set_column('C:C', 18)
        worksheet.set_column('D:D', 18)
        worksheet.set_column('E:E', 18)

        worksheet.set_default_row(23)

        # Printing settings
        worksheet.set_landscape()
        worksheet.fit_to_pages(1, 0)
        worksheet.center_horizontally()
        worksheet.set_margins(0.3, 0.3, 0.5, 0.5)

        worksheet.set_footer(
            '&LReal Estate Management&CProperty Report&RPage &P of &N'
        )

        # ==========================================
        # HELPER FUNCTIONS
        # ==========================================

        def write_cell(row, col, value, cell_format):
            if value is None or value is False:
                worksheet.write_blank(row, col, None, cell_format)

            elif isinstance(value, datetime):
                worksheet.write_datetime(row, col, value, cell_format)

            elif isinstance(value, date):
                value = datetime.combine(value, datetime.min.time())
                worksheet.write_datetime(row, col, value, cell_format)

            elif isinstance(value, bool):
                worksheet.write_boolean(row, col, value, cell_format)

            elif isinstance(value, (int, float)):
                worksheet.write_number(row, col, value, cell_format)

            else:
                worksheet.write(row, col, str(value), cell_format)

        def write_merged_value(row, value, cell_format):
            if value is None or value is False:
                value = ''

            elif isinstance(value, date) and not isinstance(value, datetime):
                value = datetime.combine(value, datetime.min.time())

            worksheet.merge_range(row, 1, row, 4, value, cell_format)

        def write_section(row, title):
            worksheet.merge_range(
                row, 0, row, 4, title, section_format
            )
            worksheet.set_row(row, 25)
            return row + 1

        # ==========================================
        # REPORT TITLE
        # ==========================================

        row = 0

        worksheet.merge_range(
            row, 0, row, 4,
            'PROPERTY REPORT',
            title_format
        )

        worksheet.set_row(row, 40)
        row += 1

        worksheet.merge_range(
            row, 0, row, 4,
            f'Property: {property_obj.name}',
            subtitle_format
        )

        worksheet.set_row(row, 28)
        row += 2

        # ==========================================
        # BASIC INFORMATION
        # ==========================================

        row = write_section(row, 'BASIC INFORMATION')

        property_type = dict(
            property_obj._fields['property_type'].selection
        ).get(property_obj.property_type, '')

        property_status = (
            'Available' if property_obj.available else 'Occupied'
        )

        status_format = (
            available_format if property_obj.available
            else occupied_format
        )

        property_data = [
            ('Property Name', property_obj.name, data_format),
            ('Property Type', property_type, data_format),
            ('Status', property_status, status_format),
            ('Agent', property_obj.agent_id.name or '', data_format),
            ('Area (sq ft)', property_obj.square_feet, number_format),
            ('Bedrooms', property_obj.bedrooms, number_format),
            ('Bathrooms', property_obj.bathrooms, number_format),
            ('Created Date', property_obj.created_date, date_format),
        ]

        for label, value, value_format in property_data:

            worksheet.write(row, 0, label, label_format)

            write_merged_value(
                row,
                value,
                value_format
            )

            worksheet.set_row(row, 25)
            row += 1

        row += 1

        # ==========================================
        # PRICING & REVENUE
        # ==========================================

        row = write_section(row, 'PRICING & REVENUE')

        pricing_data = [
            ('Monthly Rent', property_obj.price),
            ('Security Deposit', property_obj.deposit_required),
            ('Monthly Revenue', property_obj.monthly_revenue),
        ]

        for label, value in pricing_data:

            worksheet.write(row, 0, label, label_format)

            write_merged_value(
                row,
                value,
                currency_format
            )

            worksheet.set_row(row, 27)
            row += 1

        row += 2

        # ==========================================
        # LEASE HISTORY
        # ==========================================

        if property_obj.lease_ids:

            row = write_section(row, 'LEASE HISTORY')

            headers = [
                'Tenant',
                'Monthly Rent',
                'Start Date',
                'End Date',
                'Status'
            ]

            for col, header in enumerate(headers):
                worksheet.write(row, col, header, table_header_format)

            worksheet.set_row(row, 30)

            header_row = row
            row += 1

            leases = property_obj.lease_ids.sorted(
                key=lambda lease: lease.start_date,
                reverse=True
            )

            for index, lease in enumerate(leases):

                is_alt = index % 2 != 0

                text_format = (
                    table_alt_format if is_alt
                    else table_text_format
                )

                money_format = (
                    table_currency_alt_format if is_alt
                    else table_currency_format
                )

                lease_date_format = (
                    table_date_alt_format if is_alt
                    else table_date_format
                )

                tenant_name = lease.tenant_id.name or ''

                lease_state = dict(
                    lease._fields['state'].selection
                ).get(lease.state, '')

                write_cell(row, 0, tenant_name, text_format)

                write_cell(
                    row, 1,
                    lease.monthly_rent,
                    money_format
                )

                write_cell(
                    row, 2,
                    lease.start_date,
                    lease_date_format
                )

                write_cell(
                    row, 3,
                    lease.end_date,
                    lease_date_format
                )

                write_cell(row, 4, lease_state, text_format)

                worksheet.set_row(row, 25)
                row += 1

            worksheet.autofilter(
                header_row, 0,
                row - 1, 4
            )

        else:

            row = write_section(row, 'LEASE HISTORY')

            worksheet.merge_range(
                row, 0, row, 4,
                'No lease history available',
                no_data_format
            )

            row += 1

        # ==========================================
        # FINAL SETTINGS
        # ==========================================

        worksheet.freeze_panes(3, 0)

        worksheet.print_area(0, 0, row - 1, 4)

        workbook.set_properties({
            'title': f'Property Report - {property_obj.name}',
            'subject': 'Real Estate Property Details',
            'author': 'Real Estate Management',
            'category': 'Property Reports',
        })

        # ==========================================
        # GENERATE EXCEL FILE
        # ==========================================

        workbook.close()

        output.seek(0)

        filename = (
            f'Property_{property_obj.name.replace(" ", "_")}.xlsx'
        )

        return request.make_response(
            output.read(),
            headers=[
                (
                    'Content-Type',
                    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                ),
                (
                    'Content-Disposition',
                    content_disposition(filename)
                )
            ]
        )


    @http.route(
        '/real_estate/tenant/excel_export/<int:tenant_id>',
        type='http',
        auth='user'
    )
    def tenant_excel_export(self, tenant_id, **kwargs):

        tenant_obj = request.env['real_estate.tenant'].browse(tenant_id)

        if not tenant_obj.exists():
            return request.not_found()

        # Check access permissions
        tenant_obj.check_access_rights('read')
        tenant_obj.check_access_rule('read')

        # Get related leases
        leases = tenant_obj.lease_ids.sorted(
            key=lambda lease: lease.start_date or date.min,
            reverse=True
        )

        active_leases = leases.filtered(
            lambda lease: lease.state == 'active'
        )

        active_monthly_rent = sum(
            active_leases.mapped('monthly_rent')
        )

        # Create Excel workbook
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})

        worksheet = workbook.add_worksheet('Tenant Report')

        # ==========================================
        # COLOR PALETTE
        # ==========================================

        navy = '#17365D'
        blue = '#2F75B5'
        light_blue = '#D9EAF7'
        lighter_blue = '#F2F6FA'
        white = '#FFFFFF'
        dark_gray = '#404040'
        border_color = '#D6DEE8'

        green_bg = '#E2F0D9'
        green_text = '#38761D'

        orange_bg = '#FCE4D6'
        orange_text = '#C65911'

        gray_bg = '#E7E6E6'

        # ==========================================
        # FORMATS
        # ==========================================

        title_format = workbook.add_format({
            'bold': True,
            'font_size': 20,
            'font_color': white,
            'bg_color': navy,
            'align': 'left',
            'valign': 'vcenter',
            'font_name': 'Aptos',
        })

        subtitle_format = workbook.add_format({
            'font_size': 12,
            'font_color': navy,
            'bg_color': light_blue,
            'align': 'left',
            'valign': 'vcenter',
        })

        section_format = workbook.add_format({
            'bold': True,
            'font_size': 11,
            'font_color': white,
            'bg_color': blue,
            'align': 'left',
            'valign': 'vcenter',
        })

        label_format = workbook.add_format({
            'bold': True,
            'font_color': navy,
            'bg_color': lighter_blue,
            'border': 1,
            'border_color': border_color,
            'valign': 'vcenter',
        })

        data_format = workbook.add_format({
            'font_color': dark_gray,
            'border': 1,
            'border_color': border_color,
            'valign': 'vcenter',
        })

        date_format = workbook.add_format({
            'num_format': 'dd mmm yyyy',
            'font_color': dark_gray,
            'border': 1,
            'border_color': border_color,
            'align': 'center',
            'valign': 'vcenter',
        })

        currency_format = workbook.add_format({
            'num_format': '$#,##0.00',
            'font_color': navy,
            'bold': True,
            'border': 1,
            'border_color': border_color,
            'valign': 'vcenter',
        })

        # Table formats
        table_header_format = workbook.add_format({
            'bold': True,
            'font_color': white,
            'bg_color': navy,
            'border': 1,
            'border_color': white,
            'align': 'center',
            'valign': 'vcenter',
            'text_wrap': True,
        })

        table_text_format = workbook.add_format({
            'font_color': dark_gray,
            'border': 1,
            'border_color': border_color,
            'valign': 'vcenter',
        })

        table_alt_format = workbook.add_format({
            'font_color': dark_gray,
            'bg_color': lighter_blue,
            'border': 1,
            'border_color': border_color,
            'valign': 'vcenter',
        })

        table_currency_format = workbook.add_format({
            'num_format': '$#,##0.00',
            'font_color': navy,
            'border': 1,
            'border_color': border_color,
            'align': 'right',
        })

        table_currency_alt_format = workbook.add_format({
            'num_format': '$#,##0.00',
            'font_color': navy,
            'bg_color': lighter_blue,
            'border': 1,
            'border_color': border_color,
            'align': 'right',
        })

        table_date_format = workbook.add_format({
            'num_format': 'dd mmm yyyy',
            'font_color': dark_gray,
            'border': 1,
            'border_color': border_color,
            'align': 'center',
        })

        table_date_alt_format = workbook.add_format({
            'num_format': 'dd mmm yyyy',
            'font_color': dark_gray,
            'bg_color': lighter_blue,
            'border': 1,
            'border_color': border_color,
            'align': 'center',
        })

        # Status formats
        active_format = workbook.add_format({
            'bold': True,
            'font_color': green_text,
            'bg_color': green_bg,
            'border': 1,
            'border_color': border_color,
            'align': 'center',
        })

        inactive_format = workbook.add_format({
            'bold': True,
            'font_color': orange_text,
            'bg_color': orange_bg,
            'border': 1,
            'border_color': border_color,
            'align': 'center',
        })

        other_status_format = workbook.add_format({
            'font_color': dark_gray,
            'bg_color': gray_bg,
            'border': 1,
            'border_color': border_color,
            'align': 'center',
        })

        # Summary formats
        summary_label_format = workbook.add_format({
            'bold': True,
            'font_color': navy,
            'bg_color': light_blue,
            'align': 'center',
            'border': 1,
            'border_color': border_color,
        })

        summary_value_format = workbook.add_format({
            'bold': True,
            'font_size': 14,
            'font_color': navy,
            'align': 'center',
            'border': 1,
            'border_color': border_color,
        })

        summary_currency_format = workbook.add_format({
            'bold': True,
            'font_size': 14,
            'font_color': green_text,
            'num_format': '$#,##0.00',
            'align': 'center',
            'border': 1,
            'border_color': border_color,
        })

        # ==========================================
        # WORKSHEET SETTINGS
        # ==========================================

        worksheet.hide_gridlines(2)
        worksheet.set_zoom(90)
        worksheet.set_tab_color(blue)

        worksheet.set_column('A:A', 22)
        worksheet.set_column('B:B', 27)
        worksheet.set_column('C:C', 18)
        worksheet.set_column('D:E', 17)
        worksheet.set_column('F:F', 16)

        worksheet.set_default_row(25)

        worksheet.set_landscape()
        worksheet.fit_to_pages(1, 0)
        worksheet.center_horizontally()
        worksheet.set_margins(0.3, 0.3, 0.5, 0.5)

        worksheet.set_footer(
            '&LReal Estate Management&C Tenant Report&RPage &P of &N'
        )

        # ==========================================
        # HELPER FUNCTIONS
        # ==========================================

        def write_date(row, col, value, cell_format):

            if not value:
                worksheet.write_blank(
                    row, col, None, cell_format
                )

            else:
                if isinstance(value, date) and not isinstance(value, datetime):
                    value = datetime.combine(
                        value,
                        datetime.min.time()
                    )

                if isinstance(value, datetime):
                    worksheet.write_datetime(
                        row, col, value, cell_format
                    )
                else:
                    worksheet.write(
                        row, col, str(value), cell_format
                    )

        def write_section(row, title):

            worksheet.merge_range(
                row, 0, row, 5,
                title,
                section_format
            )

            worksheet.set_row(row, 28)

            return row + 1

        # ==========================================
        # REPORT HEADER
        # ==========================================

        row = 0

        worksheet.merge_range(
            row, 0, row, 5,
            'TENANT PROFILE REPORT',
            title_format
        )

        worksheet.set_row(row, 42)
        row += 1

        worksheet.merge_range(
            row, 0, row, 5,
            f'Tenant: {tenant_obj.name}',
            subtitle_format
        )

        worksheet.set_row(row, 30)
        row += 2

        # ==========================================
        # TENANT INFORMATION
        # ==========================================

        row = write_section(
            row,
            'TENANT INFORMATION'
        )

        tenant_data = [
            ('Tenant Name', tenant_obj.name or ''),
            ('Email Address', tenant_obj.email or ''),
        ]

        for label, value in tenant_data:

            worksheet.write(
                row, 0,
                label,
                label_format
            )

            worksheet.merge_range(
                row, 1, row, 5,
                value,
                data_format
            )

            row += 1

        # Date Joined
        worksheet.write(
            row, 0,
            'Date Joined',
            label_format
        )

        joined_date = tenant_obj.date_joined

        if joined_date:
            if isinstance(joined_date, date) and not isinstance(joined_date, datetime):
                joined_date = datetime.combine(
                    joined_date,
                    datetime.min.time()
                )

            worksheet.merge_range(
                row, 1, row, 5,
                joined_date,
                date_format
            )
        else:
            worksheet.merge_range(
                row, 1, row, 5,
                '',
                data_format
            )

        row += 2

        # ==========================================
        # LEASE SUMMARY & RELATED LEASES
        # Show only when leases exist
        # ==========================================

        if leases:

            # ======================================
            # LEASE SUMMARY
            # ======================================

            row = write_section(
                row,
                'LEASE SUMMARY'
            )

            worksheet.merge_range(
                row, 0, row, 1,
                'TOTAL LEASES',
                summary_label_format
            )

            worksheet.merge_range(
                row, 2, row, 3,
                'ACTIVE LEASES',
                summary_label_format
            )

            worksheet.merge_range(
                row, 4, row, 5,
                'ACTIVE MONTHLY RENT',
                summary_label_format
            )

            row += 1

            worksheet.merge_range(
                row, 0, row, 1,
                len(leases),
                summary_value_format
            )

            worksheet.merge_range(
                row, 2, row, 3,
                len(active_leases),
                summary_value_format
            )

            worksheet.merge_range(
                row, 4, row, 5,
                active_monthly_rent,
                summary_currency_format
            )

            worksheet.set_row(row, 38)
            row += 2

            # ======================================
            # RELATED LEASES
            # ======================================

            row = write_section(
                row,
                'RELATED LEASES'
            )

            headers = [
                'Lease Reference',
                'Property',
                'Monthly Rent',
                'Start Date',
                'End Date',
                'Status',
            ]

            for col, header in enumerate(headers):

                worksheet.write(
                    row, col,
                    header,
                    table_header_format
                )

            worksheet.set_row(row, 32)

            header_row = row
            row += 1

            for index, lease in enumerate(leases):

                is_alt = index % 2 != 0

                text_format = (
                    table_alt_format if is_alt
                    else table_text_format
                )

                money_format = (
                    table_currency_alt_format if is_alt
                    else table_currency_format
                )

                lease_date_format = (
                    table_date_alt_format if is_alt
                    else table_date_format
                )

                # Lease Reference
                worksheet.write(
                    row, 0,
                    lease.display_name,
                    text_format
                )

                # Related Property
                property_name = ''

                if 'property_id' in lease._fields and lease.property_id:
                    property_name = lease.property_id.display_name

                worksheet.write(
                    row, 1,
                    property_name,
                    text_format
                )

                # Monthly Rent
                worksheet.write_number(
                    row, 2,
                    lease.monthly_rent or 0.0,
                    money_format
                )

                # Start Date
                write_date(
                    row, 3,
                    lease.start_date,
                    lease_date_format
                )

                # End Date
                write_date(
                    row, 4,
                    lease.end_date,
                    lease_date_format
                )

                # Lease Status
                state_selection = lease._fields['state'].selection

                if callable(state_selection):
                    state_selection = state_selection(lease.env)

                state_label = dict(state_selection).get(
                    lease.state,
                    lease.state or ''
                )

                if lease.state == 'active':
                    status_format = active_format

                elif lease.state in ('expired', 'cancelled'):
                    status_format = inactive_format

                else:
                    status_format = other_status_format

                worksheet.write(
                    row, 5,
                    state_label,
                    status_format
                )

                worksheet.set_row(row, 28)
                row += 1

            worksheet.autofilter(
                header_row, 0,
                row - 1, 5
            )

        # ==========================================
        # FINAL SETTINGS
        # ==========================================

        worksheet.freeze_panes(3, 0)

        worksheet.print_area(
            0, 0,
            row - 1, 5
        )

        workbook.set_properties({
            'title': f'Tenant Report - {tenant_obj.name}',
            'subject': 'Tenant Information and Lease History',
            'author': 'Real Estate Management',
            'category': 'Tenant Reports',
        })

        # ==========================================
        # GENERATE EXCEL FILE
        # ==========================================

        workbook.close()

        output.seek(0)

        filename = (
            f'Tenant_{tenant_obj.name.replace(" ", "_")}.xlsx'
        )

        return request.make_response(
            output.read(),
            headers=[
                (
                    'Content-Type',
                    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                ),
                (
                    'Content-Disposition',
                    content_disposition(filename)
                )
            ]
        )