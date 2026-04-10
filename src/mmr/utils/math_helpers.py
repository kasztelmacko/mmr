from scipy.stats.norm import norm


def calculate_probability_density_function(x: float, mu: float, sigma: float) -> float:
    """Calculates the probability density function of a normal distribution.
    PDF describes the likelihood of a random variable falling within a given range.
    """
    return norm.pdf(x, mu, sigma)


def calculate_cumulative_distribution_function(x: float, mu: float, sigma: float) -> float:
    """Calculates the cumulative distribution function of a normal distribution.
    CDF describes the probability that a random variable is less than or equal to a given value.
    """
    return norm.cdf(x, mu, sigma)


def calculate_inverse_cumulative_distribution_function(p: float, mu: float, sigma: float) -> float:
    """Calculates the inverse cumulative distribution function of a normal distribution.
    ICDF describes the value that a random variable is less than or equal to a given probability.
    """
    return norm.ppf(p, mu, sigma)


def calculate_mean_correction(difference_mu: float, difference_sigma: float, draw_margin: float) -> float:
    """Computes the additive correction for the mean update.

    This functions measures the surprise of the match outcome. It determines the magnitude of the shift applied
    to a player's mean rating (mu) based ond the difference between the predicted outcome and the actual result.
    """
    t = difference_mu / difference_sigma
    epsilon = draw_margin / difference_sigma
    return norm.pdf(t - epsilon) / norm.cdf(t - epsilon)


def calculate_variance_correction(difference_mu: float, difference_sigma: float, draw_margin: float) -> float:
    """Computes the multiplicative correction for the variance update.

    This function determines the degree of uncertainity reduction (sgima shrinkage). It acts as a weight that scales
    the information gain from a match. If a match result is highly informative (like a close game), the variance correction
    will be larger, leading to a more significant narrowing of the player rating uncertainty.
    """
    t = difference_mu / difference_sigma
    epsilon = draw_margin / difference_sigma
    mean_correction = calculate_mean_correction(
        difference_mu=difference_mu, difference_sigma=difference_sigma, draw_margin=draw_margin
    )
    return mean_correction * (mean_correction + (t - epsilon))
