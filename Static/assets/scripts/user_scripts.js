$(document).ready(function() {
    $('#userTable').DataTable({
        scrollY: '250',
        scrollCollapse: true,
        paging: true,
        scrollX: true,
        responsive: true,
        dom: 'liBfrtip', // Bfrtip
        lengthMenu: [[10, 50, 100, 150, 1000, 5000, 10000, 15000, -1], [10, 50, 100, 150, 1000, 5000, 10000, 15000, "All"]],
        language: {
            searchPlaceholder: 'Search...',
            sSearch: '',
        },
        ajax: {
            url: "/users/list/",
            type: "GET",
            dataSrc: ""
        },
        columns: [
            { data: 'username' },
            { data: 'first_name' },
            { data: 'last_name' },
            { data: 'email' },
            { data: 'is_active', render: function(data) { return data ? 'Yes' : 'No'; } },
            { data: 'is_staff', render: function(data) { return data ? 'Yes' : 'No'; } },
            { data: 'id', render: function(data, type, row) {
                return `
                    ${row.can_edit ? `<button class="btn btn-primary" onclick="editUser(${data})"><i class="fe fe-edit me-2"></i></button>` : ''}
                    ${row.can_delete ? `<button class="btn btn-danger" onclick="deleteUser(${data})"><i class="bi bi-trash3"></i></button>` : ''}
                    ${row.can_assign_groups ? `<button class="btn btn-success" onclick="assignGroupsToUser(${data})"><i class="bi bi-person-plus"></i></button>` : ''}
                    ${row.can_remove_groups ? `<button class="btn btn-danger" onclick="removeGroupsFromUser(${data})"><i class="bi bi-person-dash"></i></button>` : ''}
                    ${row.can_assign_permissions ? `<button class="btn btn-success" onclick="assignPermissionsToUser(${data})"><i class="bi bi-shield-lock"></i></button>` : ''}
                    ${row.can_remove_permissions ? `<button class="btn btn-danger" onclick="removePermissionsFromUser(${data})"><i class="bi bi-shield-x"></i></button>` : ''}
                `;
            }}
        ],
        buttons: [
            'copy', 'csv', 'excelHtml5', 'pdfHtml5', 'print'
        ]
    });

    $('#adduser').on('click', function() {
        addUser();
    });

    $('#saveUserButton').on('click', function() {
    
        saveOrUpdateUser();
    });

    $('#saveAssignedGroups').on('click',function(){
        saveAssignedGroups();
    })

    $('#saveRemovedGroups').on('click',function(){
        saveRemovedGroups();
    })

    window.addUser = function() {
        $('#userForm')[0].reset();  // Reset the form to clear previous entries
        $('#userId').val('');  // Ensure no ID is set for a new creation
        $('#userModalLabel').text('Add New User');  // Change modal title
        $('#userModal').modal('show');  // Show the modal
    };

    window.editUser = function(id) {
        $.ajax({
            url: `/users/edit/${id}`,
            type: 'GET',
            success: function(data) {
                if(data.error) {
                    Swal.fire('Error', data.error, 'error');
                } else {
                    $('#email').val(data.email);
                    $('#username').val(data.username);
                    $('#first_name').val(data.first_name);
                    $('#last_name').val(data.last_name);
                    $('#is_active').val(data.is_active.toString()).trigger('change');
                    $('#is_staff').val(data.is_staff.toString()).trigger('change');
                    $('#userId').val(data.id);
                    $('#userModalLabel').text('Edit User');
                    $('#userModal').modal('show');
                }
            },
            error: function(xhr, status, error) {
                Swal.fire('Error', 'Failed to fetch user details: ' + xhr.responseText, 'error');
            }
        });
    };


    $('#saveAssignedPermissionsButton').on('click', saveAssignedPermissions);
    $('#saveRemovedPermissionsButton').on('click', saveRemovedPermissions);



    // the delete function
    window.deleteUser = function(id) {
        Swal.fire({
            title: 'Are you sure?',
            text: "This action cannot be undone!",
            icon: 'warning',
            showCancelButton: true,
            confirmButtonColor: '#3085d6',
            cancelButtonColor: '#d33',
            confirmButtonText: 'Yes, delete it!'
        }).then((result) => {
            if (result.isConfirmed) {
                $.ajax({
                    url: `/system/users/delete/${id}/`,
                    type: 'POST',
                    success: function(response) {
                        $('#userTable').DataTable().ajax.reload(null, false);
                        Swal.fire('Deleted!', 'User has been deleted.', 'success');
                    },
                    error: function(xhr, ajaxOptions, thrownError) {
                        Swal.fire('Error!', xhr.responseJSON.error, 'error');
                    }
                });
            }
        });
    };

    function saveOrUpdateUser() {
        event.preventDefault();
        var id = $('#userId').val();
        var url = id ? `/users/edit/${id}/` : '/users/add/';
        var formData = $('#userForm').serialize();
    
        $.ajax({
            url: url,
            method: 'POST',
            data: formData,
            success: function(response) {
                $('#userModal').modal('hide');
                $('#userTable').DataTable().ajax.reload();
                Swal.fire({
                    icon: 'success',
                    title: id ? 'Updated' : 'Added',
                    text: response.message || (id ? 'User updated successfully!' : 'New user created successfully!')
                });
            },
            error: function(xhr) {
                var errorMsg = xhr.responseJSON && xhr.responseJSON.error ? xhr.responseJSON.error : 'Unknown error occurred';
                Swal.fire({
                    icon: 'error',
                    title: 'Error',
                    text: errorMsg
                });
            }
        });
    }







    window.openPasswordModal = function(userId) {
        $('#passwordForm')[0].reset();
        $('#passwordModal').data('userId', userId);
        $('#passwordModal').modal('show');
    };

    // Change Password
    window.changeUserPassword = function() {
        var userId = $('#passwordModal').data('userId');
        var newPassword = $('#newPassword').val();
        var confirmNewPassword = $('#confirmNewPassword').val();

        // Check if the new password and confirm new password are the same
        if (newPassword !== confirmNewPassword) {
            Swal.fire({
                icon: 'error',
                title: 'Password mismatch',
                text: 'New password and confirm password do not match.'
            });
            return; // Stop the function if the passwords do not match
        }

        // If passwords match, proceed with the AJAX call
        $.ajax({
            url: '/users/' + userId + '/change-password/',
            type: 'POST',
            data: {
                new_password: newPassword,
                csrfmiddlewaretoken: $('#csrfToken').val()
            },
            success: function(response) {
                $('#passwordModal').modal('hide');
                Swal.fire({
                    icon: 'success',
                    title: 'Password Changed',
                    text: 'Password changed successfully.'
                });
            },
            error: function() {
                Swal.fire({
                    icon: 'error',
                    title: 'Error',
                    text: 'Failed to change password.'
                });
            }
        });
    };


    




    window.assignGroupsToUser = function(userId) {
        $('#userId').val(userId);
        $.ajax({
            url: `/users/${userId}/assignable-groups/`,
            type: 'GET',
            success: function(data) {
                var container = $('#assignableGroups');
                container.empty(); // Clear previous entries
                data.groups.forEach(function(group) {
                    var checkbox = $('<input>').attr({
                        type: 'checkbox',
                        id: 'group_' + group.id,
                        name: 'groups',
                        value: group.id,
                        class: 'group-checkbox'
                    });
                    var label = $('<label>').attr('for', 'group_' + group.id).text(group.name);
                    container.append($('<div>').append(checkbox).append(label));
                });

                $('#assignGroupsToUser').modal('show');
            },
            error: function() {
                Swal.fire('Error', 'Failed to fetch groups', 'error');
            }
        });
    };




    $('#searchGroups').keyup(function() {
        var searchText = $(this).val().toLowerCase();
        $('#assignableGroups label').each(function() {
            var currentLabel = $(this).text().toLowerCase();
            $(this).closest('div').toggle(currentLabel.includes(searchText));
        });
    });



    window.removeGroupsFromUser = function(userId) {
        $('#userId').val(userId);
        // Fetch groups assigned to the user
        $.ajax({
            url: `/users/${userId}/removable-groups/`,
            type: 'GET',
            success: function(data) {
                var container = $('#removableGroups');
                container.empty(); // Clear previous entries
                data.groups.forEach(function(group) {
                    var checkbox = $('<input>').attr({
                        type: 'checkbox',
                        id: 'groupRemove_' + group.id,
                        name: 'groups',
                        value: group.id,
                        class: 'group-checkbox'
                    });
                    var label = $('<label>').attr('for', 'groupRemove_' + group.id).text(group.name);
                    container.append($('<div>').append(checkbox).append(label));
                });
                $('#removeGroupsModal').modal('show');
            },
            error: function() {
                Swal.fire('Error', 'Failed to fetch groups', 'error');
            }
        });
    };

    $('#searchRemoveGroups').keyup(function() {
        var searchText = $(this).val().toLowerCase();
        $('#removableGroups label').each(function() {
            var currentLabel = $(this).text().toLowerCase();
            $(this).closest('div').toggle(currentLabel.includes(searchText));
        });
    });




    function saveAssignedGroups() {
        var userId = $('#userId').val();  // Assuming userId is stored
        var selectedGroups = [];
        // Get all checked checkboxes from the container
        $('#assignableGroups input[type="checkbox"]:checked').each(function() {
            selectedGroups.push($(this).val());
        });

        console.log('UserID:', userId, 'Groups:', selectedGroups);  // Debugging output

        $.post(`/users/${userId}/assign-groups/`, {
            groups: selectedGroups
        }, function(response) {
            $('#assignGroupsToUser').modal('hide');
            Swal.fire('Updated!', 'Groups assigned successfully.', 'success');
        }).fail(function() {
            Swal.fire('Error!', 'Failed to assign groups.', 'error');
        });
    }


    function saveRemovedGroups() {
        var userId = $('#userId').val();  // Assuming userId is stored
        var selectedGroups = [];
        $('#removableGroups input[type="checkbox"]:checked').each(function() {
            selectedGroups.push($(this).val());
        });

        $.post(`/users/${userId}/remove-groups/`, {
            groups: selectedGroups
        }, function(response) {
            $('#removeGroupsModal').modal('hide');
            Swal.fire('Updated!', 'Groups removed successfully.', 'success');
        }).fail(function() {
            Swal.fire('Error!', 'Failed to remove groups.', 'error');
        });
    }




    var permissionsData = []; // Store all permissions data here

function loadPermissions(permissions) {
    permissionsData = permissions;
    renderPermissions(permissionsData); // Initial render with all permissions
}

function renderPermissions(data) {
    var container = $('#assignablePermissions');
    container.empty(); // Clear previous entries
    data.forEach(function(permission) {
        var checkbox = $('<input>').attr({
            type: 'checkbox',
            id: 'perm_' + permission.id,
            name: 'permissions',
            value: permission.id,
            class: 'permission-checkbox'
        });
        var label = $('<label>').attr('for', 'perm_' + permission.id).text(permission.name);
        container.append($('<div>').append(checkbox).append(label));
    });
}

$('#searchPermissions').on('keyup', function() {
    var searchText = $(this).val().toLowerCase();
    var filteredPermissions = permissionsData.filter(permission => permission.name.toLowerCase().includes(searchText));
    renderPermissions(filteredPermissions); // Re-render permissions based on search
});

// Assuming permissions are loaded when the modal is triggered
window.assignPermissionsToUser = function(userId) {
    $('#userId').val(userId);
    $.ajax({
        url: `/users/${userId}/assignable-permissions/`,
        type: 'GET',
        success: function(data) {
            loadPermissions(data.permissions);
            $('#assignPermissionsModal').modal('show');
        },
        error: function() {
            Swal.fire('Error', 'Failed to fetch permissions', 'error');
        }
    });
};


    window.removePermissionsFromUser = function(userId) {
        $('#userId').val(userId);
        $.ajax({
            url: `/users/${userId}/removable-permissions/`,
            type: 'GET',
            success: function(data) {
                var container = $('#removablePermissions');
                container.empty(); // Clear previous entries
                data.permissions.forEach(function(permission) {
                    var checkbox = $('<input>').attr({
                        type: 'checkbox',
                        id: 'permRemove_' + permission.id,
                        name: 'permissions',
                        value: permission.id,
                        class: 'permission-checkbox'
                    });
                    var label = $('<label>').attr('for', 'permRemove_' + permission.id).text(permission.name);
                    container.append($('<div>').append(checkbox).append(label));
                });
                $('#removePermissionsModal').modal('show');
            },
            error: function() {
                Swal.fire('Error', 'Failed to fetch permissions', 'error');
            }
        });
    };


    $('#searchRemovePermissions').on('keyup', function() {
            var searchText = $(this).val().toLowerCase();
            $('#removablePermissions div').each(function() {
                var permissionName = $(this).text().toLowerCase();
                $(this).toggle(permissionName.includes(searchText));
            });
        });



    function saveAssignedPermissions() {
        var userId = $('#userId').val();  // Retrieve the user ID stored earlier
        var selectedPermissions = [];
        $('#assignablePermissions input[type="checkbox"]:checked').each(function() {
            selectedPermissions.push($(this).val());
        });

        $.ajax({
            url: `/users/${userId}/assign-permissions/`,
            type: 'POST',
            data: {
                'permissions': selectedPermissions,
                'csrfmiddlewaretoken': $('input[name="csrfmiddlewaretoken"]').val()  // CSRF token for Django
            },
            traditional: true,  // This ensures jQuery encodes the array correctly
            success: function(response) {
                $('#assignPermissionsModal').modal('hide');
                Swal.fire('Success', 'Permissions assigned successfully.', 'success');
            },
            error: function(xhr) {
                Swal.fire('Error', 'Failed to assign permissions: ' + xhr.responseText, 'error');
            }
        });
    }


    function saveRemovedPermissions() {
        var userId = $('#userId').val();  // Retrieve the user ID stored earlier
        var selectedPermissions = [];
        $('#removablePermissions input[type="checkbox"]:checked').each(function() {
            selectedPermissions.push($(this).val());
        });

        $.ajax({
            url: `/users/${userId}/remove-permissions/`,
            type: 'POST',
            data: {
                'permissions': selectedPermissions,
                'csrfmiddlewaretoken': $('input[name="csrfmiddlewaretoken"]').val()  // CSRF token for Django
            },
            traditional: true,  // This ensures jQuery encodes the array correctly
            success: function(response) {
                $('#removePermissionsModal').modal('hide');
                Swal.fire('Success', 'Permissions removed successfully.', 'success');
            },
            error: function(xhr) {
                Swal.fire('Error', 'Failed to remove permissions: ' + xhr.responseText, 'error');
            }
        });
    }







});

