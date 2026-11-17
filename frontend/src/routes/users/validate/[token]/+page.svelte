<script>
    import { page } from "$app/state";
    import ValidateAccount from "$lib/components/users/validate-account.svelte";
</script>

<section class="mt-2">
    <ValidateAccount token={page.params.token ?? ""} />
</section>
