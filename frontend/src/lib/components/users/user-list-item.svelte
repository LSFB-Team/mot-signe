<script>
    import {User} from '$lib/entities/user.js'

    /** @type {User} */
    export let user
</script>

<tr>
    <th scope="row">
        <i class="bi bi-person-fill"></i> Admin
    </th>
    <td>{user.lastname}</td>
    <td>{user.firstname}</td>
    <td>{user.username}</td>
    <td>
        <button class="btn btn-sm btn-outline-danger">Exclure</button>
    </td>
</tr>