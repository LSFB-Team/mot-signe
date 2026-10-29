/**
 * @typedef {object} UserConstructorOptions Options for creating a new User instance.
 * @property {string} id - The unique identifier for the user (UUID).
 * @property {string} username - The user's login or display name. Must be unique.
 * @property {string} [firstname] - The user's first name. Optional.
 * @property {string} [lastname] - The user's last name. Optional.
 * @property {string} [email] - The user's email address. Optional.
 */

/**
 * Represents a user within the application.
 * Contains user identification, profile information, and associated data like lexicons.
 */
export class User {
    /** @type {string} The user's unique identifier. */
    id
    /** @type {string} The user's username. */
    username
    /** @type {string | undefined} The user's first name, if provided. */
    firstname
    /** @type {string | undefined} The user's last name, if provided. */
    lastname
    /** @type {string | undefined} The user's email address, if provided. */
    email

    /**
     * Creates an instance of the User class.
     * Initializes the user properties based on the provided options.
     *
     * @param {UserConstructorOptions} options - The configuration object for creating the user.
     */
    constructor(
        {
            id,
            username,
            firstname,
            lastname,
            email,
        },
    ) {
        this.id = id
        this.username = username
        this.firstname = firstname
        this.lastname = lastname
        this.email = email
    }
}