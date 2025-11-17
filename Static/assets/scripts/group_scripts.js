
// Get CSRF token from cookies
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = jQuery.trim(cookies[i]);
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

var csrftoken = getCookie('csrftoken');


$(document).ready(function() {
    var table = $('#roleGroupTable').DataTable({
        scrollY: '250px',
        scrollCollapse: true,
        paging: true,
        scrollX: true,
        responsive: true,
        dom: 'liBfrtip',  // Define the elements to include in the control elements area
        lengthMenu: [[10, 50, 100, 150, -1], [10, 50, 100, 150, "All"]],
        language: {
            searchPlaceholder: 'Search...',
            sSearch: ''
        },
        ajax: {
            url: "/api/groups/",  // Endpoint to fetch groups
            type: "GET",
            dataSrc: ""  // Data source, assuming the server returns an array
        },
        columns: [
            { data: 'name', title: 'Group Name' },
            {
                data: 'id',
                title: 'Actions',
                render: function(data, type, row) {
                    return `
                        <button class="btn btn-success btn-edit" data-id="${data}"><i class="bi bi-pencil"></i></button>
                        <button class="btn btn-danger btn-delete" data-id="${data}"><i class="bi bi-trash"></i></button>
                        <button class="btn btn-info btn-perms" data-id="${data}"><i class="bi bi-key"></i></button>
                    `;
                },
                orderable: false  // Disable ordering on actions column
            }
        ],
        buttons: [
            'copy', 'csv', 'excel', 'pdf', 'print'
        ]
    });




   
    $('#addGroup').on('click', function() {
        openModalForEdit(); // Function to open modal for adding a new group
    });





    $('#roleGroupTable').on('click', '.btn-edit', function() {
        var groupId = $(this).data('id');
        openModalForEdit(groupId);
    });

    // Delete Group
    $('#roleGroupTable').on('click', '.btn-delete', function() {
        var groupId = $(this).data('id');
        deleteGroup(groupId);
    });

    // Delete Group
    $('#roleGroupTable').on('click', '.btn-perms', function() {
        var groupId = $(this).data('id');
        openPermissionsModal(groupId);
    });
        



    // Function to open a modal for editing or adding new group
    function openModalForEdit(groupId = null) {
    if (groupId) {
        // Fetch group details and populate form for editing
        $.ajax({
            url: `/api/groups/${groupId}/`,
            type: 'GET',
            success: function(data) {
                console.log(data);  // Useful for debugging
                $('#name').val(data.name);  // Make sure 'name' matches your input field's ID
                $('#groupId').val(data.id);  // Storing groupId to know if it's edit
                $('#groupModalLabel').text('Edit Group');  // Optional: Change modal title
                $('#groupModal').modal('show');
            },
            error: function(xhr) {
                console.error("Error fetching group details:", xhr.responseText);
            }
        });
    } else {
        // Clear form for adding
        $('#name').val('');  // Clear the name input
        $('#groupId').val('');  // Ensure groupId is cleared
        $('#groupModalLabel').text('Add New Group');  // Optional: Change modal title
        $('#groupModal').modal('show');
    }
}




    $('#saveGroup').on('click', function() {
        var groupId = $('#groupId').val();
        var url = groupId ? `/api/groups/${groupId}/` : '/api/groups/';
        var groupName = $('#name').val();

        $.ajax({
            url: url,
            type: 'POST',
            headers: {'X-CSRFToken': csrftoken},
            contentType: 'application/json',
            data: JSON.stringify({ name: groupName }),
            success: function(response) {
                $('#groupModal').modal('hide');
                Swal.fire({
                    title: 'Success!',
                    text: response.message,
                    icon: 'success',
                    confirmButtonText: 'Ok'
                }).then((result) => {
                    if (result.isConfirmed) {
                        $('#roleGroupTable').DataTable().ajax.reload(null, false); // Reload without resetting paging
                    }
                });
            },
            error: function(xhr) {
                Swal.fire({
                    title: 'Error!',
                    text: xhr.responseText,
                    icon: 'error',
                    confirmButtonText: 'Ok'
                });
            }
        });
    });




    function deleteGroup(groupId) {
        Swal.fire({
            title: 'Are you sure?',
            text: "You won't be able to revert this!",
            icon: 'warning',
            showCancelButton: true,
            confirmButtonColor: '#3085d6',
            cancelButtonColor: '#d33',
            confirmButtonText: 'Yes, delete it!'
        }).then((result) => {
            if (result.isConfirmed) {
                $.ajax({
                    url: `/api/groups/${groupId}/`,
                    type: 'DELETE',
                    headers: {'X-CSRFToken': csrftoken},
                    success: function() {
                        Swal.fire('Deleted!', 'The group has been deleted.', 'success').then(() => {
                            $('#roleGroupTable').DataTable().ajax.reload(null, false); // Reload the DataTable
                        });
                    },
                    error: function(xhr) {
                        Swal.fire('Error!', 'Failed to delete the group: ' + xhr.responseText, 'error');
                    }
                });
            }
        });
    }






    var currentGroupId = null;  // Variable to store the current group ID

    function openPermissionsModal(groupId) {
        currentGroupId = groupId;  // Set the current group ID
        $.ajax({
            url: `/api/groups/${groupId}/permissions/`,
            type: 'GET',
            success: function(response) {
                const container = $('#permissionsContainer');
                container.empty();
                Object.keys(response.permissions).forEach(function(groupKey) {
                    let groupBlock = $('<div class="col-3"><strong>' + groupKey.split(" | ")[1] + '</strong></div>');
                    let list = $('<ul class="list-unstyled">');
                    response.permissions[groupKey].forEach(function(perm) {
                        let checked = response.current_permissions.includes(perm.id) ? 'checked' : '';
                        list.append(`<li><input type="checkbox" class="form-check-input" id="perm_${perm.id}" ${checked}> <label for="perm_${perm.id}">${perm.name}</label></li>`);
                    });
                    groupBlock.append(list);
                    container.append(groupBlock);
                });
                $('#permissionsModal').modal('show');
            }
        });
    }


    // Add search functionality
    $('#searchPermission').on('keyup', function() {
        var value = $(this).val().toLowerCase();
        $("#permissionsContainer li").filter(function() {
            $(this).toggle($(this).text().toLowerCase().indexOf(value) > -1)
        });
    });


     $('#savePermissionsButton').on('click', function() {
        if (currentGroupId) {
            submitPermissionsUpdate(currentGroupId);
        } else {
            Swal.fire({
                title: 'Error!',
                text: 'No group selected.',
                icon: 'error',
                confirmButtonText: 'OK'
            });
        }
    });







    function submitPermissionsUpdate(groupId) {
    var allCheckboxes = $('#permissionsContainer input[type="checkbox"]');
    var addFormData = new FormData();
    var removeFormData = new FormData();

    allCheckboxes.each(function() {
        var permId = $(this).attr('id').split('_')[1];
        if ($(this).is(':checked') && !$(this).data('original')) {
            addFormData.append('permission_ids', permId);
        } else if (!$(this).is(':checked') && $(this).data('original')) {
            removeFormData.append('permission_ids', permId);
        }
    });

    // Function to handle AJAX requests
    function sendPermissionUpdate(formData, action) {
        formData.append('action', action);

        $.ajax({
            url: `/api/groups/${groupId}/permissions/`,
            type: 'POST',
            headers: {'X-CSRFToken': csrftoken},
            processData: false,
            contentType: false,
            data: formData,
            success: function(response) {
                Swal.fire({
                    title: 'Success!',
                    text: 'Permissions updated successfully',
                    icon: 'success'
                }).then(() => {
                    $('#permissionsModal').modal('hide');
                });
            },
            error: function(xhr) {
                Swal.fire({
                    title: 'Error!',
                    text: 'Failed to update permissions: ' + xhr.responseText,
                    icon: 'error'
                });
            }
        });
    }

    // Sending requests separately for added and removed permissions
    if (addFormData.has('permission_ids')) {
        sendPermissionUpdate(addFormData, 'add');
    }
    if (removeFormData.has('permission_ids')) {
        sendPermissionUpdate(removeFormData, 'remove');
    }
}

});

