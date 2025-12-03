
frappe.pages['agency-banking-trans'].on_page_load = function(wrapper) {
    var page = frappe.ui.make_app_page({
        parent: wrapper,
        title: 'Dashboard',
        single_column: true
    });

    // Add single Deposits button
    page.add_button('Deposits', () => {
        showDepositDialog();
    }).addClass('btn-primary');

    // Deposit Entry Dialog
    function showDepositDialog() {
        const hasOpeningRole = frappe.user_roles.includes('Opening Bank Balance');

        const dialog = new frappe.ui.Dialog({
            title: 'Bank Deposit Entry',
            fields: [
                {
                    fieldname: 'posting_date',
                    label: 'Posting Date',
                    fieldtype: 'Date',
                    reqd: 1,
                    default: frappe.datetime.get_today()
                },
                {
                    fieldname: 'bank',
                    label: 'Bank',
                    fieldtype: 'Select',
                    options: ['CBZ', 'ZB'],
                    reqd: 1,
                    
                    onchange: function() {
                        // Update service field when bank changes
                        const bankValue = dialog.get_value('bank');
                        if (bankValue) {
                            dialog.set_value('service', bankValue + ' Bank');
                        }
                    }
                },
                {
                    label: 'Service',
                    fieldname: 'service',
                    fieldtype: 'Data',
                    reqd: 1,
                    read_only: 1,
                    hidden: true
                },
                {
                    fieldname: 'customer_name',
                    label: 'Transaction Title',
                    fieldtype: 'Data',
                    reqd: 1
                },
                {
                    fieldname: 'amount',
                    label: 'Amount',
                    fieldtype: 'Currency',
                    reqd: 1
                },
                {
                    fieldname: 'branch',
                    label: 'Branch',
                    fieldtype: 'Link',
                    options: 'Branch',
                    default: hasOpeningRole ? '' : null,
                    hidden: !hasOpeningRole
                },
                {
                    fieldname: 'currency',
                    label: 'Currency',
                    fieldtype: 'Link',
                    options: 'Currency',
                    reqd: 1,
                    default: 'USD'
                }
            ],
            primary_action_label: 'Submit',
            primary_action: (values) => {
                frappe.call({
                    method: 'agency_banking.agency_banking.doctype.ab_transaction.ab_transaction.create_ab_transaction',
                    args: {
                        posting_date: values.posting_date,
                        bank: values.bank,
                        amount: values.amount,
                        currency: values.currency,
                        service: values.service,
                        branch: values.branch,
                        customer_name: values.customer_name
                    },
                    callback: (r) => {
                        if (r.message) {
                            frappe.show_alert({
                                message: __('Transaction created successfully'),
                                indicator: 'green'
                            });
                            dialog.hide();
                        }
                    },
                    error: (r) => {
                        frappe.show_alert({
                            message: __('Failed to create transaction'),
                            indicator: 'red'
                        });
                    }
                });
            }
        });

        dialog.show();
    }



    const dashboardCSS = `
        <style>
            .smarttransport-dashboard {
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
                background: #ffffff;
                color: #374151;
                min-height: 100vh;
                padding: 1.5rem;
                margin: -15px;
            }

            .dashboard-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 2rem;
                padding-bottom: 1.5rem;
                border-bottom: 1px solid #e5e7eb;
            }

            .dashboard-title {
                font-size: 2rem;
                font-weight: 700;
                color: #111827;
                background: linear-gradient(135deg, #3b82f6, #8b5cf6);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
            }

            .role-indicator {
                background: rgba(59, 130, 246, 0.1);
                border: 1px solid rgba(59, 130, 246, 0.2);
                border-radius: 20px;
                padding: 0.5rem 1rem;
                color: #3b82f6;
                font-size: 0.875rem;
                font-weight: 500;
            }

            .dashboard-actions {
                display: flex;
                gap: 1rem;
                align-items: center;
            }

            .search-container {
                position: relative;
            }

            .dashboard-search {
                background: #f9fafb;
                border: 1px solid #d1d5db;
                border-radius: 12px;
                padding: 0.75rem 1rem 0.75rem 2.5rem;
                color: #374151;
                width: 300px;
                transition: all 0.3s ease;
            }

            .dashboard-search:focus {
                outline: none;
                border-color: #3b82f6;
                box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
                background: #ffffff;
            }

            .search-icon {
                position: absolute;
                left: 0.75rem;
                top: 50%;
                transform: translateY(-50%);
                color: #9ca3af;
                width: 16px;
                height: 16px;
            }

            .notification-btn {
                background: #f9fafb;
                border: 1px solid #d1d5db;
                border-radius: 12px;
                padding: 0.75rem;
                color: #6b7280;
                cursor: pointer;
                transition: all 0.3s ease;
                position: relative;
            }

            .notification-btn:hover {
                background: rgba(59, 130, 246, 0.1);
                color: #3b82f6;
                transform: translateY(-2px);
                border-color: #3b82f6;
            }

            .notification-badge {
                position: absolute;
                top: -4px;
                right: -4px;
                background: #ef4444;
                color: white;
                border-radius: 50%;
                width: 18px;
                height: 18px;
                font-size: 0.75rem;
                display: flex;
                align-items: center;
                justify-content: center;
            }

            .stats-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
                gap: 1.5rem;
                margin-bottom: 2rem;
            }

            .stat-card {
                background: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 16px;
                padding: 1.5rem;
                position: relative;
                overflow: hidden;
                transition: all 0.3s ease;
                cursor: pointer;
                box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);
            }

            .stat-card:hover {
                transform: translateY(-4px);
                box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
                border-color: #d1d5db;
            }

            .stat-card::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                height: 2px;
                background: var(--accent-color);
            }

            .stat-card.vehicles { --accent-color: linear-gradient(90deg, #3b82f6, #1d4ed8); }
            .stat-card.routes { --accent-color: linear-gradient(90deg, #10b981, #059669); }
            .stat-card.passengers { --accent-color: linear-gradient(90deg, #f59e0b, #d97706); }
            .stat-card.efficiency { --accent-color: linear-gradient(90deg, #8b5cf6, #7c3aed); }
            .stat-card.revenue { --accent-color: linear-gradient(90deg, #06b6d4, #0891b2); }
            .stat-card.status { --accent-color: linear-gradient(90deg, #84cc16, #65a30d); }

            .stat-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 1rem;
            }

            .stat-title {
                color: #6b7280;
                font-size: 0.875rem;
                font-weight: 500;
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }

            .stat-icon {
                width: 40px;
                height: 40px;
                border-radius: 10px;
                display: flex;
                align-items: center;
                justify-content: center;
                color: white;
            }

            .stat-value {
                font-size: 2.5rem;
                font-weight: 700;
                color: #335fbc;
                margin-bottom: 0.5rem;
            }

            .stat-change {
                display: flex;
                align-items: center;
                gap: 0.25rem;
                font-size: 0.875rem;
            }

            .stat-change.positive { color: #10b981; }
            .stat-change.negative { color: #ef4444; }
            .stat-change.neutral { color: #335fbc; }

            .charts-grid {
                display: grid;
                grid-template-columns: 2fr 1fr;
                gap: 1.5rem;
                margin-bottom: 2rem;
            }

            .chart-card {
                background: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 16px;
                padding: 1.5rem;
                position: relative;
                overflow: hidden;
                box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);
            }

            .chart-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 1.5rem;
            }

            .chart-title {
                font-size: 1.25rem;
                font-weight: 600;
                color: #111827;
            }

            .chart-filters {
                display: flex;
                gap: 0.5rem;
            }

            .filter-btn {
                background: #f3f4f6;
                border: 1px solid #d1d5db;
                border-radius: 8px;
                padding: 0.5rem 1rem;
                color: #374151;
                font-size: 0.875rem;
                cursor: pointer;
                transition: all 0.3s ease;
            }

            .filter-btn:hover, .filter-btn.active {
                background: #3b82f6;
                color: #ffffff;
                border-color: #3b82f6;
                transform: translateY(-1px);
            }

            .chart-placeholder {
                height: 300px;
                background: linear-gradient(135deg, #f3f4f6, #e5e7eb);
                border-radius: 12px;
                display: flex;
                align-items: center;
                justify-content: center;
                color: #6b7280;
                font-style: italic;
                position: relative;
                overflow: hidden;
                border: 1px dashed #d1d5db;
            }

            .activity-item {
                display: flex;
                align-items: center;
                gap: 1rem;
                padding: 1rem 0;
                border-bottom: 1px solid #f3f4f6;
                transition: all 0.3s ease;
                cursor: pointer;
            }

            .activity-item:hover {
                background: #f9fafb;
                margin: 0 -1rem;
                padding: 1rem;
                border-radius: 8px;
            }

            .activity-item:last-child {
                border-bottom: none;
            }

            .activity-icon {
                width: 40px;
                height: 40px;
                border-radius: 10px;
                display: flex;
                align-items: center;
                justify-content: center;
                flex-shrink: 0;
            }

            .activity-content {
                flex: 1;
            }

            .activity-title {
                color: #111827;
                font-weight: 500;
                margin-bottom: 0.25rem;
            }

            .activity-time {
                color: #6b7280;
                font-size: 0.875rem;
            }

            .quick-actions {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
                gap: 1rem;
                margin-bottom: 2rem;
            }

            .quick-action-btn {
                background: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
                padding: 1rem;
                color: #374151;
                text-decoration: none;
                display: flex;
                align-items: center;
                gap: 0.75rem;
                transition: all 0.3s ease;
                cursor: pointer;
                box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);
            }

            .quick-action-btn:hover {
                transform: translateY(-2px);
                background: #3b82f6;
                border-color: #3b82f6;
                color: #ffffff;
                box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
            }

            .hidden {
                display: none !important;
            }

            @media (max-width: 1024px) {
                .charts-grid {
                    grid-template-columns: 1fr;
                }
            }

            @media (max-width: 768px) {
                .dashboard-header {
                    flex-direction: column;
                    gap: 1rem;
                    align-items: stretch;
                }

                .dashboard-actions {
                    flex-direction: column;
                }

                .dashboard-search {
                    width: 100%;
                }

                .stats-grid {
                    grid-template-columns: 1fr;
                }
            }
        </style>
    `;

    // Dashboard functionality
    class SmartTransportDashboard {
        constructor() {
            this.currentUser = frappe.session.user;
            this.userRoles = frappe.user_roles;
            this.userRole = this.determineUserRole();
            this.initializeEventHandlers();
            // this.loadDashboardData();
            this.startRealTimeUpdates();
        }

        determineUserRole() {
            // Check user roles to determine primary role
            if (this.userRoles.includes('System Manager') || this.userRoles.includes('Administrator')) {
                return 'Admin';
            }
            return 'Admin'; // Default fallback
        }

        renderDashboard() {
            const dashboardHTML = `
                <div class="smarttransport-dashboard">
                    ${this.renderHeader()}
                    ${this.renderQuickActions()}
                </div>
            `;

            $(page.body).html(dashboardCSS + dashboardHTML);
        }

        renderHeader() {
            return ``;
        }

        getDashboardTitle() {
            const titles = {
                'Admin': 'System Overview',
            };
            return titles[this.userRole] || 'Dashboard';
        }

        renderSearchBar() {
            const placeholders = {
                'Admin': 'Search...',

            };

            return `
                <div class="search-container">
                    <svg class="search-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="m21 21-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path>
                    </svg>
                    <input type="text" class="dashboard-search" placeholder="${placeholders[this.userRole]}">
                </div>
            `;
        }

        renderNotificationButton() {
            return `

            `;
        }

        renderQuickActions() {
            const actions = this.getQuickActions();
            if (!actions.length) return '';

            return `
                <section class="quick-actions">
                    ${actions.map(action => `
                        <div class="quick-action-btn" data-action="${action.action}">
                            <div class="stat-icon" style="background: ${action.color}; width: 32px; height: 32px;">
                                ${action.icon}
                            </div>
                            <span>${action.label}</span>
                        </div>
                    `).join('')}
                </section>
            `;
        }

        getQuickActions() {
            const actions = {
                'Admin': [
                    {
                        label: 'Withdrawals',
                        action: 'new-withdrawal-bank',
                        color: 'linear-gradient(135deg, #3b82f6, #1d4ed8)',
                        icon: '<svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path></svg>'
                    },
                    {
                        label: 'DSTV',
                        action: 'new-dstv',
                        color: 'linear-gradient(135deg, #3b82f6, #1d4ed8)',
                        icon: '<svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path></svg>'
                    },

                    {
                        label: 'School Fees',
                        action: 'new-school-fees',
                        color: 'linear-gradient(135deg, #10b981, #059669)',
                        icon: '<svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path></svg>'
                    },
                     {
                        label: 'ZESA',
                        action: 'new-zesa',
                        color: 'linear-gradient(135deg, #1013b9, #052096)',
                        icon: '<svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path></svg>'
                    }
                ]

            };

            return actions[this.userRole] || [];
        }




        renderStatCard(stat) {
            return `
                <div class="stat-card ${stat.class}" data-doctype="${stat.doctype || ''}">
                    <div class="stat-header">
                        <span class="stat-title">${stat.title}</span>
                        <div class="stat-icon" style="background: var(--accent-color);">
                            ${stat.icon}
                        </div>
                    </div>
                    <div class="stat-value" id="${stat.id}" style="color:#031b4d !important;">${stat.value || '-'}</div>
                    <div class="stat-change ${stat.changeType || 'positive'}">
                        <svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 17L17 7M17 7H7M17 7V17"></path>
                        </svg>
                        <span id="${stat.id}-change">${stat.change || 'Loading...'}</span>
                    </div>
                </div>
            `;
        }

        renderChartsSection() {
            return `
                <section class="charts-grid">
                    ${this.renderMainChart()}
                    ${this.renderActivityFeed()}
                </section>
            `;
        }

        renderMainChart() {
            const chartConfig = this.getChartConfig();
            return `
                <div class="chart-card">
                    <div class="chart-header">
                        <h3 class="chart-title">${chartConfig.title}</h3>
                        <div class="chart-filters">
                            ${chartConfig.filters.map(filter => `
                                <button class="filter-btn ${filter.active ? 'active' : ''}" data-filter="${filter.value}">
                                    ${filter.label}
                                </button>
                            `).join('')}
                        </div>
                    </div>
                    <div class="chart-placeholder" id="main-chart">
                        <div>${chartConfig.placeholder}</div>
                    </div>
                </div>
            `;
        }

        getChartConfig() {
            const configs = {
                'Admin': {
                    title: 'System Analytics',
                    placeholder: 'Loading system analytics...',
                    filters: [
                        {label: 'Overview', value: 'overview', active: true},
                        {label: 'ZESA', value: 'zesa', active: false},
                        {label: 'DSTV', value: 'dstv', active: false},
                    ]
                }

            };

            return configs[this.userRole] || configs['Admin'];
        }

        renderActivityFeed() {
            return `
                <div class="chart-card">
                    <div class="chart-header">
                        <h3 class="chart-title">${this.getActivityTitle()}</h3>
                    </div>
                    <div id="activity-feed">
                        <div class="activity-item">
                            <div class="activity-icon" style="background: linear-gradient(135deg, #10b981, #059669);">
                                <svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                                </svg>
                            </div>
                            <div class="activity-content">
                                <div class="activity-title">Dashboard initialized</div>
                                <div class="activity-time">Just now</div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
        }

        getActivityTitle() {
            const titles = {
                'Admin': 'System Activity',
            };
            return titles[this.userRole] || 'Recent Activity';
        }

        initializeEventHandlers() {
            // Render dashboard first
            this.renderDashboard();

            // Search functionality
            $(document).on('input', '.dashboard-search', (e) => {
                this.handleSearch(e.target.value);
            });

            // Notification button
            $(document).on('click', '.notification-btn', () => {
                this.showNotifications();
            });

            // Filter buttons
            $(document).on('click', '.filter-btn', (e) => {
                const btn = $(e.target);
                $('.filter-btn').removeClass('active');
                btn.addClass('active');
                this.filterRecords(btn.data('filter'));
            });

            // Quick action buttons
            $(document).on('click', '.quick-action-btn', (e) => {
                const action = $(e.currentTarget).data('action');
                this.handleQuickAction(action);
            });

            // Stat card clicks
            $(document).on('click', '.stat-card', (e) => {
                const doctype = $(e.currentTarget).data('doctype');
                if (doctype) {
                    this.openDocTypeList(doctype);
                }
            });

            // Activity items
            $(document).on('click', '.activity-item', (e) => {
                this.handleActivityClick(e);
            });
        }



        async getDocCount(doctype, filters = {}) {
            try {
                // Build filter object based on user role
                let finalFilters = { ...filters };



                const result = await frappe.db.count(doctype, finalFilters);
                return result;
            } catch (error) {
                console.error(`Error getting count for ${doctype}:`, error);
                return 0;
            }
        }

        async loadRoleSpecificActivity() {
            try {
                let recentDocs = [];

                if (this.userRole === 'Admin') {
                    // Admin sees all recent activity
                    recentDocs = await frappe.db.get_list('AB Transaction', {
                        fields: ['name', 'creation'],
                        limit: 5,
                        order_by: 'creation desc'
                    });

                }

                this.renderActivityItems(recentDocs);

            } catch (error) {
                console.error('Error loading role-specific activity:', error);
            }
        }

        renderActivityItems(docs) {
            let activityHTML = '';

            docs.forEach((doc, index) => {
                const timeAgo = this.getTimeAgo(doc.creation);
                const iconColor = this.getActivityIconColor(index);
                const activityText = this.getActivityText(doc);

                activityHTML += `
                    <div class="activity-item" data-doctype="Bank Transaction" data-docname="${doc.name}">
                        <div class="activity-icon" style="background: ${iconColor};">
                        </div>
                        <div class="activity-content">
                            <div class="activity-title">${activityText}</div>
                            <div class="activity-time">${timeAgo}</div>
                        </div>
                    </div>
                `;
            });

            $('#activity-feed').html(activityHTML);
        }

        getActivityText(doc) {
            if (this.userRole === 'Admin') {
                return `Bank Transaction ${doc.name}`;
            }
            return `Request ${doc.name} updated`;
        }

        getActivityIcon(status) {
            const icons = {
                'Pending': '<svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>',
                'Assigned': '<svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>',
                'In Transit': '<svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>',
                'Completed': '<svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>'
            };
            return icons[status] || icons['Pending'];
        }

        getActivityIconColor(index) {
            const colors = [
                'linear-gradient(135deg, #10b981, #059669)',
                'linear-gradient(135deg, #3b82f6, #1d4ed8)',
                'linear-gradient(135deg, #f59e0b, #d97706)',
                'linear-gradient(135deg, #8b5cf6, #7c3aed)',
                'linear-gradient(135deg, #ef4444, #dc2626)'
            ];
            return colors[index % colors.length];
        }

        getTimeAgo(dateString) {
            const now = new Date();
            const date = new Date(dateString);
            const diffMs = now - date;
            const diffMins = Math.floor(diffMs / 60000);
            const diffHours = Math.floor(diffMs / 3600000);
            const diffDays = Math.floor(diffMs / 86400000);

            if (diffMins < 1) return 'Just now';
            if (diffMins < 60) return `${diffMins} minutes ago`;
            if (diffHours < 24) return `${diffHours} hours ago`;
            return `${diffDays} days ago`;
        }

        handleQuickAction(action) {
            const actions = {
                // Admin actions
                'new-withdrawal-bank': () => frappe.new_doc('AB Transaction', {'hidden_service': 'Bank Withdrawal'}),
                'new-dstv': () => frappe.new_doc('AB Transaction', {'hidden_service': 'DSTV', 'transaction_type': 'Cash-In'}),
                'new-school-fees': () => frappe.new_doc('AB Transaction', {'hidden_service': 'School Fees', 'transaction_type': 'Cash-In'}),
                'new-zesa': () => frappe.new_doc('AB Transaction', {'hidden_service': 'ZESA', 'transaction_type': 'Cash-In'}),

            };

            if (actions[action]) {
                actions[action]();
            } else {
                frappe.show_alert({
                    message: `Action "${action}" not implemented yet`,
                    indicator: 'orange'
                });
            }
        }


        filterRecords(filter) {
            const placeholder = $('#main-chart');
            placeholder.html('<div class="loading">Loading filtered data...</div>');

            setTimeout(() => {
                const filterTexts = {
                    'Admin': {
                        'overview': 'Showing system overview',

                    }
                };

                const text = filterTexts[this.userRole]?.[filter] || 'Loading data...';
                placeholder.html(`<div>${text}</div>`);
            }, 1000);
        }

        openDocTypeList(doctype) {
            let filters = {};

            frappe.set_route('List', doctype, filters);
        }

        handleActivityClick(e) {
            const item = $(e.currentTarget);
            const doctype = item.data('doctype');
            const docname = item.data('docname');

            if (doctype && docname) {
                frappe.set_route('Form', doctype, docname);
            }
        }

        startRealTimeUpdates() {
            // Update dashboard every 30 seconds
            setInterval(() => {
                this.updateStatCards();
            }, 30000);
        }

        updateStatCards() {
            // Add subtle animation to indicate real-time updates
            $('.stat-value').each(function() {
                $(this).css('color', '#3b82f6');
                setTimeout(() => {
                    $(this).css('color', '#3b82f6');
                }, 1000);
            });
        }
    }

    // Initialize dashboard
    const dashboard = new SmartTransportDashboard();

    // Make dashboard instance available globally for debugging
    window.smartTransportDashboard = dashboard;
};

