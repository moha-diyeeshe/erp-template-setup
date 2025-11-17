$(function (e) {

    // basic datatable
    $('#datatable-basic').DataTable({
        language: {
            searchPlaceholder: 'Search...',
            sSearch: '',
        },
        "pageLength": 10,
        // scrollX: true
    });
    // basic datatable

    // responsive datatable
    $('#responsiveDataTable').DataTable({
        responsive: true,
        language: {
            searchPlaceholder: 'Search...',
            sSearch: '',
        },
        "pageLength": 10,
    });
    // responsive datatable

    // responsive modal datatable
    $('#responsivemodal-DataTable').DataTable({
        responsive: {
            details: {
                display: $.fn.dataTable.Responsive.display.modal({
                    header: function (row) {
                        var data = row.data();
                        return data[0] + ' ' + data[1];
                    }
                }),
                renderer: $.fn.dataTable.Responsive.renderer.tableAll({
                    tableClass: 'table'
                })
            }
        },
        language: {
            searchPlaceholder: 'Search...',
            sSearch: '',
        },
        "pageLength": 10,
    });
    // responsive modal datatable

    // file export datatable
    $('#file-export').DataTable({
        dom: 'Bfrtip',
        buttons: [
            'copy', 'csv', 'excel', 'pdf', 'print'
        ],
        language: {
            searchPlaceholder: 'Search...',
            sSearch: '',
        },
        scrollX: true
    });
    // file export datatable

    // delete row datatable
    var table = $('#delete-datatable').DataTable({
        language: {
            searchPlaceholder: 'Search...',
            sSearch: '',
        }
    });
    $('#delete-datatable tbody').on('click', 'tr', function () {
        if ($(this).hasClass('selected')) {
            $(this).removeClass('selected');
        }
        else {
            table.$('tr.selected').removeClass('selected');
            $(this).addClass('selected');
        }
    });
    $('#button').on("click", function () {
        table.row('.selected').remove().draw(false);
    });
    // delete row datatable

    // scroll vertical
    $('#scroll-vertical').DataTable({
        scrollY: '500px',
        scrollCollapse: true,
        paging: true,
        scrollX: true,
        responsive: true,
        dom: 'liBfrtip', // Bfrtip   
        "lengthMenu": [[10, 50, 100, 150,1000, 5000, 10000, 15000, -1], [10, 50, 100, 150,1000, 5000, 10000, 15000, "All"]],
        language: {
            searchPlaceholder: 'Search...',
            sSearch: '',
        },
        buttons: [
            'copy', 'csv',
            {
                extend: 'excelHtml5',
                title: 'ggggggggg',
                exportOptions: {
                    stripHtml: true
                }
            },
            {
                extend: 'pdfHtml5',
                title: 'beco PDF',
                customize: function (doc) {
                    doc.content.splice(1, 0, {
                        margin: [0, -70, 0, 12],
                        alignment: 'center',
                        
                        fit: [550, 550]
                    });
                }
            },
            {
                extend: 'print',
                title: '',
                customize: function (win) {
                    $(win.document.body)
                        .css('font-size', '15pt')
                        .prepend(
                            '<div style="text-align: center; margin-bottom: 20px;">' +
                            '<img src="../assets/logo.jpg" style="width: 100px; height: auto; display: block; margin: 0 auto;" />' +
                            '<h2 style="margin: 10px 0;">Beco the power</h2>' +
                            '</div>'
                        );

                    $(win.document.body).find('table')
                        .addClass('compact')
                        .css('font-size', 'inherit');
                }

            },
            
            {
                text: 'Download',
                action: function (e, dt, node, config) {
                    // Add functionality for the download action, e.g., download a file
                    alert('Download button clicked');
                }
            },
            {
                text: 'Approve',
                action: function (e, dt, node, config) {
                    // Add functionality for the download action, e.g., download a file
                    alert('Approve button clicked');
                }
            },
        ],
        
        
    });
    // scroll vertical

    // hidden columns
    $('#hidden-columns').DataTable({
        columnDefs: [
            {
                target: 2,
                visible: false,
                searchable: false,
            },
            {
                target: 3,
                visible: false,
            },
        ],
        language: {
            searchPlaceholder: 'Search...',
            sSearch: '',
        },
        "pageLength": 10,
        // scrollX: true
    });
    // hidden columns
    
    // add row datatable
    var t = $('#add-row').DataTable({
        
        language: {
            searchPlaceholder: 'Search...',
            sSearch: '',
        },
    });
    var counter = 1;
    $('#addRow').on('click', function () {
        t.row.add([counter + '.1', counter + '.2', counter + '.3', counter + '.4', counter + '.5']).draw(false);
        counter++;
    });
    // add row datatable

});
