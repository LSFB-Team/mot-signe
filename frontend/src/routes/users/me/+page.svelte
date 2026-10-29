<script>
    import UserProfile from "$lib/components/users/user-profile.svelte";
    import NeedAuthentication from "$lib/components/need-authentication.svelte";
</script>

<section class="mt-2">
    <NeedAuthentication>
        <UserProfile />
    </NeedAuthentication>
</section>
