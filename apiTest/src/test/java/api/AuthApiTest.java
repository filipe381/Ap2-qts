package api;

import org.junit.BeforeClass;
import org.junit.Test;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * Testes de API (JUnit) para o backend IBMEC Research Stars.
 *
 * Os testes batem nos endpoints REST reais expostos pela API
 * (POST /auth/login, GET /courses, GET /professors), espelhando o fluxo de
 * login usado pelo teste Selenium.
 *
 * A URL base e lida da variavel de ambiente API_BASE_URL; o padrao aponta para
 * a aplicacao rodando localmente. No Jenkins ela e definida como
 * http://host.docker.internal:8080/api/v1 para alcancar a API publicada no host.
 *
 * Pre-requisito: a aplicacao Research Stars precisa estar no ar
 * (cd ibmec-research-stars && docker compose up -d).
 */
public class AuthApiTest {

    private static final String BASE_URL =
            envOrDefault("API_BASE_URL", "http://localhost:8080/api/v1");

    // Credenciais do administrador semeado (DataInitializer / V2__seed_admin.sql).
    private static final String ADMIN_EMAIL = "admin@ibmec.br";
    private static final String ADMIN_PASSWORD = "admin123";

    private static final HttpClient CLIENT = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(10))
            .build();

    @BeforeClass
    public static void banner() {
        System.out.println("[AuthApiTest] Usando API_BASE_URL = " + BASE_URL);
    }

    // ----- POST /auth/login -------------------------------------------------

    @Test
    public void testLoginAdminComCredenciaisValidasRetorna200ETokens() throws Exception {
        HttpResponse<String> response = postJson("/auth/login",
                json("email", ADMIN_EMAIL, "password", ADMIN_PASSWORD));

        assertEquals("login do admin deveria retornar 200", 200, response.statusCode());
        String body = response.body();
        assertTrue("resposta deveria conter um token JWT", body.contains("\"token\""));
        assertTrue("resposta deveria conter o e-mail do admin", body.contains(ADMIN_EMAIL));
        assertTrue("resposta deveria trazer o papel ADMIN", body.contains("\"role\":\"ADMIN\""));
    }

    @Test
    public void testLoginComSenhaErradaERejeitado() throws Exception {
        HttpResponse<String> response = postJson("/auth/login",
                json("email", ADMIN_EMAIL, "password", "senha-errada"));

        assertTrue("senha errada nao deveria autenticar (status " + response.statusCode() + ")",
                response.statusCode() >= 400);
        assertFalse("resposta de falha nao deveria conter token",
                response.body().contains("\"token\""));
    }

    @Test
    public void testLoginComUsuarioInexistenteERejeitado() throws Exception {
        HttpResponse<String> response = postJson("/auth/login",
                json("email", "naoexiste@ibmec.br", "password", "qualquer123"));

        assertTrue("usuario inexistente nao deveria autenticar (status " + response.statusCode() + ")",
                response.statusCode() >= 400);
        assertFalse("resposta de falha nao deveria conter token",
                response.body().contains("\"token\""));
    }

    @Test
    public void testLoginComCredenciaisVaziasERejeitado() throws Exception {
        HttpResponse<String> response = postJson("/auth/login",
                json("email", "", "password", ""));

        assertTrue("credenciais vazias nao deveriam autenticar (status " + response.statusCode() + ")",
                response.statusCode() >= 400);
    }

    // ----- GET /courses (publico) ------------------------------------------

    @Test
    public void testListarCursosEhPublicoERetornaArray() throws Exception {
        HttpResponse<String> response = get("/courses", null);

        assertEquals("GET /courses deveria ser publico e retornar 200", 200, response.statusCode());
        assertTrue("corpo deveria ser um array JSON",
                response.body().trim().startsWith("["));
    }

    // ----- GET /professors (protegido) -------------------------------------

    @Test
    public void testEndpointProtegidoExigeAutenticacao() throws Exception {
        HttpResponse<String> response = get("/professors", null);

        assertTrue("sem token, /professors deveria negar acesso (401/403), veio "
                        + response.statusCode(),
                response.statusCode() == 401 || response.statusCode() == 403);
    }

    // ----- Helpers ----------------------------------------------------------

    private static HttpResponse<String> postJson(String path, String jsonBody) throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(BASE_URL + path))
                .timeout(Duration.ofSeconds(15))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(jsonBody))
                .build();
        return CLIENT.send(request, HttpResponse.BodyHandlers.ofString());
    }

    private static HttpResponse<String> get(String path, String bearerToken) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create(BASE_URL + path))
                .timeout(Duration.ofSeconds(15))
                .GET();
        if (bearerToken != null) {
            builder.header("Authorization", "Bearer " + bearerToken);
        }
        return CLIENT.send(builder.build(), HttpResponse.BodyHandlers.ofString());
    }

    /** Monta um objeto JSON simples a partir de pares chave/valor (strings). */
    private static String json(String... keyValues) {
        StringBuilder sb = new StringBuilder("{");
        for (int i = 0; i < keyValues.length; i += 2) {
            if (i > 0) {
                sb.append(",");
            }
            sb.append("\"").append(escape(keyValues[i])).append("\":")
              .append("\"").append(escape(keyValues[i + 1])).append("\"");
        }
        return sb.append("}").toString();
    }

    private static String escape(String value) {
        return value.replace("\\", "\\\\").replace("\"", "\\\"");
    }

    private static String envOrDefault(String name, String fallback) {
        String value = System.getenv(name);
        return (value == null || value.isBlank()) ? fallback : value;
    }
}
