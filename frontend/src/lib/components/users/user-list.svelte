<script>
    import UserListItem from './user-list-item.svelte'
    import {User} from '$lib/entities/user.js'

    const user = new User()
</script>


<table class="table">
    <thead>
    <tr>
        <th scope="col"></th>
        <th scope="col">Nom</th>
        <th scope="col">Prénom</th>
        <th scope="col">Pseudonyme</th>
        <th scope="col"></th>
    </tr>
    </thead>
    <tbody>
    <UserListItem {user}/>
    <UserListItem {user}/>
    <UserListItem {user}/>
    <UserListItem {user}/>
    <UserListItem {user}/>
    <UserListItem {user}/>
    <UserListItem {user}/>
    <UserListItem {user}/>
    </tbody>
</table>