package com.thetreasure.app

import android.app.Application
import android.content.Context
import android.graphics.BitmapFactory
import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.systemBarsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.lightColorScheme
import androidx.compose.ui.Alignment
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import okhttp3.Interceptor
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.MultipartBody
import okhttp3.OkHttpClient
import okhttp3.RequestBody.Companion.toRequestBody
import retrofit2.Response
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Multipart
import retrofit2.http.POST
import retrofit2.http.Part
import retrofit2.http.Path

private val Context.dataStore by preferencesDataStore("the_treasure")
private val tokenKey = stringPreferencesKey("token")

private val TreasureBackground = Color(0xFFF7F1E3)
private val TreasureSurface = Color(0xFFFFFAF3)
private val TreasureSurfaceStrong = Color(0xFFFFFFFF)
private val TreasureSurfaceMuted = Color(0xFFF4EAD8)
private val TreasurePrimary = Color(0xFF0F766E)
private val TreasurePrimaryDark = Color(0xFF115E59)
private val TreasureGold = Color(0xFFB7791F)
private val TreasureText = Color(0xFF1D2430)
private val TreasureMuted = Color(0xFF5C6675)
private val TreasureBorder = Color(0xFFDED4C6)
private val TreasureLocked = Color(0xFFE8DFD2)
private val TreasureError = Color(0xFFB91C1C)
private val TreasureSuccess = Color(0xFF047857)
private val TreasureWarning = Color(0xFFB45309)
private val TreasureInfo = Color(0xFF2563EB)

private val TreasureColorScheme = lightColorScheme(
    primary = TreasurePrimary,
    onPrimary = Color.White,
    secondary = TreasureGold,
    onSecondary = Color.White,
    background = TreasureBackground,
    onBackground = TreasureText,
    surface = TreasureSurface,
    onSurface = TreasureText,
    surfaceVariant = TreasureSurfaceMuted,
    onSurfaceVariant = TreasureMuted,
    outline = TreasureBorder,
    error = TreasureError,
    onError = Color.White,
)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            TheTreasureTheme {
                TreasureApp()
            }
        }
    }
}

@Serializable
data class LoginRequest(val username: String, val password: String)

@Serializable
data class UserSummary(val id: Int, val username: String)

@Serializable
data class LoginResponse(val token: String, val user: UserSummary)

@Serializable
data class GameSummary(
    val id: Int,
    val title: String,
    val description: String,
    @SerialName("host_nickname") val hostNickname: String,
    @SerialName("treasure_title") val treasureTitle: String,
    val status: String,
    @SerialName("participation_type") val participationType: String,
    @SerialName("max_explorers") val maxExplorers: Int,
    @SerialName("approved_count") val approvedCount: Int,
    @SerialName("audience_enabled") val audienceEnabled: Boolean,
    @SerialName("announced_at") val announcedAt: String? = null,
)

@Serializable
data class CertificateSummary(
    val id: Int,
    @SerialName("certificate_code") val certificateCode: String,
    val status: String,
)

@Serializable
data class GameDetail(
    val id: Int,
    val title: String,
    val description: String,
    @SerialName("host_nickname") val hostNickname: String,
    @SerialName("treasure_title") val treasureTitle: String,
    val status: String,
    @SerialName("participation_type") val participationType: String,
    @SerialName("max_explorers") val maxExplorers: Int,
    @SerialName("approved_count") val approvedCount: Int,
    @SerialName("audience_enabled") val audienceEnabled: Boolean,
    @SerialName("announced_at") val announcedAt: String? = null,
    @SerialName("first_hint_published") val firstHintPublished: Boolean,
    @SerialName("my_participation_status") val myParticipationStatus: String? = null,
    @SerialName("my_certificate") val myCertificate: CertificateSummary? = null,
)

@Serializable
data class Participation(
    val id: Int,
    @SerialName("game_id") val gameId: Int,
    val status: String,
    @SerialName("requested_at") val requestedAt: String,
    @SerialName("approved_at") val approvedAt: String? = null,
)

@Serializable
data class JoinResponse(
    @SerialName("participation_id") val participationId: Int,
    val status: String,
    val message: String,
)

@Serializable
data class Hint(
    val id: Int,
    val title: String,
    @SerialName("content_text") val contentText: String,
    @SerialName("image_url") val imageUrl: String? = null,
    @SerialName("hint_type") val hintType: String,
    @SerialName("is_first_hint") val isFirstHint: Boolean,
    @SerialName("is_personal") val isPersonal: Boolean,
    @SerialName("published_at") val publishedAt: String? = null,
)

@Serializable
data class JigsawBoardPiece(
    @SerialName("piece_id") val pieceId: Int,
    val row: Int,
    val col: Int,
    @SerialName("piece_index") val pieceIndex: Int,
    @SerialName("is_unlocked") val isUnlocked: Boolean,
    @SerialName("image_url") val imageUrl: String? = null,
)

@Serializable
data class JigsawBoardResponse(
    @SerialName("game_id") val gameId: Int,
    @SerialName("template_id") val templateId: Int? = null,
    @SerialName("grid_size") val gridSize: Int? = null,
    @SerialName("total_pieces") val totalPieces: Int,
    @SerialName("unlocked_count") val unlockedCount: Int,
    val pieces: List<JigsawBoardPiece> = emptyList(),
)

@Serializable
data class HintRequestBody(@SerialName("request_message") val requestMessage: String)

@Serializable
data class HintRequestResponse(
    val id: Int,
    val status: String,
    @SerialName("request_message") val requestMessage: String,
    @SerialName("requested_at") val requestedAt: String,
)

@Serializable
data class ClaimVerification(
    val decision: String? = null,
    @SerialName("similarity_score") val similarityScore: Double? = null,
    val message: String? = null,
)

@Serializable
data class ClaimCertificateSummary(
    val id: Int,
    @SerialName("certificate_code") val certificateCode: String,
    val status: String? = null,
)

@Serializable
data class TreasureClaimResponse(
    val id: Int,
    val status: String,
    @SerialName("claim_message") val claimMessage: String,
    @SerialName("claim_image_url") val claimImageUrl: String? = null,
    val verification: ClaimVerification? = null,
    val certificate: ClaimCertificateSummary? = null,
    @SerialName("created_at") val createdAt: String,
)

@Serializable
data class Certificate(
    val id: Int,
    @SerialName("game_title") val gameTitle: String,
    @SerialName("treasure_title") val treasureTitle: String,
    @SerialName("certificate_code") val certificateCode: String,
    val status: String,
    @SerialName("issued_at") val issuedAt: String,
    @SerialName("expires_at") val expiresAt: String,
)

@Serializable
data class AudienceStatus(
    @SerialName("game_id") val gameId: Int,
    val title: String,
    val status: String,
    @SerialName("approved_count") val approvedCount: Int,
    @SerialName("max_explorers") val maxExplorers: Int,
    @SerialName("first_hint_published") val firstHintPublished: Boolean,
    @SerialName("claim_submitted_count") val claimSubmittedCount: Int,
    @SerialName("certificate_issued") val certificateIssued: Boolean,
    @SerialName("completed_at") val completedAt: String? = null,
)

@Serializable
data class AudienceEvent(
    val id: Int,
    @SerialName("event_type") val eventType: String,
    val message: String,
    @SerialName("created_at") val createdAt: String,
)

interface TreasureApi {
    @POST("api/auth/login/")
    suspend fun login(@Body request: LoginRequest): LoginResponse

    @GET("api/games/")
    suspend fun games(): List<GameSummary>

    @GET("api/games/{gameId}/")
    suspend fun gameDetail(@Path("gameId") gameId: Int): GameDetail

    @POST("api/games/{gameId}/join/")
    suspend fun join(@Path("gameId") gameId: Int): JoinResponse

    @GET("api/games/{gameId}/my-participation/")
    suspend fun myParticipation(@Path("gameId") gameId: Int): Response<Participation>

    @GET("api/games/{gameId}/hints/")
    suspend fun hints(@Path("gameId") gameId: Int): List<Hint>

    @GET("api/games/{gameId}/jigsaw-board/")
    suspend fun jigsawBoard(@Path("gameId") gameId: Int): JigsawBoardResponse

    @POST("api/games/{gameId}/hint-requests/")
    suspend fun requestHint(@Path("gameId") gameId: Int, @Body body: HintRequestBody): HintRequestResponse

    @Multipart
    @POST("api/games/{gameId}/claims/")
    suspend fun claim(
        @Path("gameId") gameId: Int,
        @Part("claim_message") message: okhttp3.RequestBody,
        @Part image: MultipartBody.Part,
    ): TreasureClaimResponse

    @GET("api/certificates/")
    suspend fun certificates(): List<Certificate>

    @GET("api/games/{gameId}/audience/status/")
    suspend fun audienceStatus(@Path("gameId") gameId: Int): AudienceStatus

    @GET("api/games/{gameId}/audience/events/")
    suspend fun audienceEvents(@Path("gameId") gameId: Int): List<AudienceEvent>
}

class TokenStore(private val context: Context) {
    suspend fun read(): String? = context.dataStore.data.map { it[tokenKey] }.first()
    suspend fun write(token: String) {
        context.dataStore.edit { it[tokenKey] = token }
    }
}

class TreasureRepository(private val context: Context) {
    private val tokenStore = TokenStore(context)
    private val json = Json { ignoreUnknownKeys = true }
    private val api = Retrofit.Builder()
        .baseUrl(BuildConfig.BASE_URL)
        .client(
            OkHttpClient.Builder()
                .addInterceptor(Interceptor { chain ->
                    val token = kotlinx.coroutines.runBlocking { tokenStore.read() }
                    val request = chain.request().newBuilder()
                    if (!token.isNullOrBlank()) request.header("Authorization", "Token $token")
                    chain.proceed(request.build())
                })
                .build()
        )
        .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
        .build()
        .create(TreasureApi::class.java)

    suspend fun login(username: String, password: String): LoginResponse {
        val response = api.login(LoginRequest(username, password))
        tokenStore.write(response.token)
        return response
    }

    suspend fun games() = api.games()
    suspend fun gameDetail(gameId: Int) = api.gameDetail(gameId)
    suspend fun join(gameId: Int) = api.join(gameId)
    suspend fun hints(gameId: Int) = api.hints(gameId)
    suspend fun jigsawBoard(gameId: Int) = api.jigsawBoard(gameId)
    suspend fun requestHint(gameId: Int, message: String) = api.requestHint(gameId, HintRequestBody(message))
    suspend fun certificates() = api.certificates()
    suspend fun audienceStatus(gameId: Int) = api.audienceStatus(gameId)
    suspend fun audienceEvents(gameId: Int) = api.audienceEvents(gameId)

    suspend fun submitClaim(gameId: Int, message: String, uri: Uri): TreasureClaimResponse {
        val bytes = context.contentResolver.openInputStream(uri)?.use { it.readBytes() } ?: ByteArray(0)
        val body = bytes.toRequestBody("image/*".toMediaType())
        val image = MultipartBody.Part.createFormData("claim_image", "claim.jpg", body)
        val claimMessage = message.trim().ifBlank { "보물을 찾았습니다." }
        val messageBody = claimMessage.toRequestBody("text/plain".toMediaType())
        return api.claim(gameId, messageBody, image)
    }
}

class TreasureViewModel(application: Application) : AndroidViewModel(application) {
    private val repository = TreasureRepository(application)
    var loading by mutableStateOf(false)
        private set
    var error by mutableStateOf<String?>(null)
        private set
    var games by mutableStateOf<List<GameSummary>>(emptyList())
        private set
    var selectedGame by mutableStateOf<GameDetail?>(null)
        private set
    var hints by mutableStateOf<List<Hint>>(emptyList())
        private set
    var jigsawBoard by mutableStateOf<JigsawBoardResponse?>(null)
        private set
    var jigsawBoardError by mutableStateOf<String?>(null)
        private set
    var certificates by mutableStateOf<List<Certificate>>(emptyList())
        private set
    var audienceStatus by mutableStateOf<AudienceStatus?>(null)
        private set
    var audienceEvents by mutableStateOf<List<AudienceEvent>>(emptyList())
        private set
    var message by mutableStateOf<String?>(null)
        private set

    fun login(username: String, password: String, onDone: () -> Unit) = launch {
        repository.login(username, password)
        loadGames()
        onDone()
    }

    fun loadGames() = launch { games = repository.games() }
    fun loadGame(gameId: Int) = launch { selectedGame = repository.gameDetail(gameId) }
    fun join(gameId: Int) = launch {
        val response = repository.join(gameId)
        message = response.message
        selectedGame = repository.gameDetail(gameId)
    }
    fun loadHints(gameId: Int) {
        viewModelScope.launch {
            loading = true
            error = null
            jigsawBoardError = null
            try {
                hints = repository.hints(gameId)
                try {
                    jigsawBoard = repository.jigsawBoard(gameId)
                } catch (e: Exception) {
                    jigsawBoard = null
                    jigsawBoardError = e.message ?: "직소퍼즐 힌트판을 불러오지 못했습니다."
                }
            } catch (e: Exception) {
                error = e.message ?: "요청에 실패했습니다."
            } finally {
                loading = false
            }
        }
    }
    fun requestHint(gameId: Int, text: String, onDone: () -> Unit) = launch {
        repository.requestHint(gameId, text)
        message = "추가 힌트를 요청했습니다."
        onDone()
    }
    fun submitClaim(gameId: Int, text: String, uri: Uri, onDone: () -> Unit) = launch {
        val response = repository.submitClaim(gameId, text, uri)
        val baseMessage = response.verification?.message ?: "발견 신고를 제출했습니다."
        message = response.certificate?.let { "$baseMessage 인증서가 발급되었습니다: ${it.certificateCode}" } ?: baseMessage
        onDone()
    }
    fun loadCertificates() = launch { certificates = repository.certificates() }
    fun loadAudienceStatus(gameId: Int) = launch { audienceStatus = repository.audienceStatus(gameId) }
    fun loadAudienceEvents(gameId: Int) = launch { audienceEvents = repository.audienceEvents(gameId) }

    private fun launch(block: suspend () -> Unit) {
        viewModelScope.launch {
            loading = true
            error = null
            try {
                block()
            } catch (e: Exception) {
                error = e.message ?: "요청에 실패했습니다."
            } finally {
                loading = false
            }
        }
    }
}

@Composable
fun TheTreasureTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = TreasureColorScheme) {
        Surface(modifier = Modifier.fillMaxSize(), color = TreasureBackground, contentColor = TreasureText) {
            content()
        }
    }
}

@Composable
fun TreasureCard(modifier: Modifier = Modifier, onClick: (() -> Unit)? = null, content: @Composable ColumnScope.() -> Unit) {
    val shape = RoundedCornerShape(18.dp)
    val cardModifier = modifier
        .fillMaxWidth()
        .padding(vertical = 6.dp)
        .border(1.dp, TreasureBorder, shape)
    if (onClick != null) {
        Card(
            modifier = cardModifier.clickable { onClick() },
            shape = shape,
            colors = CardDefaults.cardColors(containerColor = TreasureSurfaceStrong, contentColor = TreasureText),
            content = { Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp), content = content) },
        )
    } else {
        Card(
            modifier = cardModifier,
            shape = shape,
            colors = CardDefaults.cardColors(containerColor = TreasureSurfaceStrong, contentColor = TreasureText),
            content = { Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp), content = content) },
        )
    }
}

@Composable
fun StatusBadge(status: String, modifier: Modifier = Modifier) {
    val color = when (status) {
        "APPROVED", "PUBLISHED", "CONFIRMED", "COMPLETED", "ISSUED", "RESPONDED" -> TreasureSuccess
        "REQUESTED", "SUBMITTED", "ANNOUNCED" -> TreasureWarning
        "IN_PROGRESS", "EXTRA_HINT" -> TreasurePrimary
        "CANCELLED", "REJECTED", "EXPIRED" -> TreasureError
        "FIRST_HINT", "REDEEMED" -> TreasureGold
        else -> TreasureInfo
    }
    val label = when (status) {
        "DRAFT" -> "작성 중"
        "ANNOUNCED" -> "공표됨"
        "IN_PROGRESS" -> "진행 중"
        "COMPLETED" -> "종료됨"
        "CANCELLED" -> "취소됨"
        "REQUESTED" -> "요청됨"
        "APPROVED" -> "승인됨"
        "REJECTED" -> "거절됨"
        "ISSUED" -> "발급됨"
        "REDEEMED" -> "사용 완료"
        "FIRST_HINT" -> "첫 힌트"
        "EXTRA_HINT" -> "추가 조각"
        else -> status
    }
    Text(
        "$status · $label",
        color = color,
        fontWeight = FontWeight.Bold,
        style = MaterialTheme.typography.labelMedium,
        modifier = modifier
            .background(color.copy(alpha = 0.12f))
            .border(1.dp, color.copy(alpha = 0.28f), RoundedCornerShape(999.dp))
            .padding(horizontal = 10.dp, vertical = 5.dp),
    )
}

@Composable
fun PrimaryButton(text: String, onClick: () -> Unit, modifier: Modifier = Modifier, enabled: Boolean = true) {
    Button(
        onClick = onClick,
        enabled = enabled,
        colors = ButtonDefaults.buttonColors(
            containerColor = TreasurePrimary,
            contentColor = Color.White,
            disabledContainerColor = TreasureSurfaceMuted,
            disabledContentColor = TreasureMuted,
        ),
        modifier = modifier.fillMaxWidth().height(46.dp),
    ) { Text(text, fontWeight = FontWeight.Bold) }
}

@Composable
fun SecondaryButton(text: String, onClick: () -> Unit, modifier: Modifier = Modifier) {
    Button(
        onClick = onClick,
        colors = ButtonDefaults.buttonColors(
            containerColor = TreasureSurface,
            contentColor = TreasurePrimaryDark,
            disabledContainerColor = TreasureSurfaceMuted,
            disabledContentColor = TreasureMuted,
        ),
        modifier = modifier.fillMaxWidth().height(44.dp),
    ) { Text(text, fontWeight = FontWeight.Bold) }
}

@Composable
fun SectionHeader(title: String, subtitle: String? = null) {
    Column(Modifier.fillMaxWidth().padding(top = 8.dp, bottom = 4.dp)) {
        Text(title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
        subtitle?.let { Text(it, color = TreasureMuted, style = MaterialTheme.typography.bodySmall) }
    }
}

@Composable
fun InfoRow(label: String, value: String) {
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
        Text(label, color = TreasureMuted, fontWeight = FontWeight.Bold)
        Text(value, color = TreasureText, maxLines = 2, overflow = TextOverflow.Ellipsis)
    }
}

@Composable
fun EmptyState(title: String, detail: String) {
    TreasureCard {
        Text(title, fontWeight = FontWeight.Bold)
        Text(detail, color = TreasureMuted)
    }
}

@Composable
fun TreasureApp(viewModel: TreasureViewModel = viewModel()) {
    val nav = rememberNavController()
    NavHost(navController = nav, startDestination = "login") {
        composable("login") { LoginScreen(viewModel) { nav.navigate("game_board") { popUpTo("login") { inclusive = true } } } }
        composable("game_board") {
            GameBoardScreen(viewModel, onGame = { nav.navigate("game_detail/$it") }, onCertificates = { nav.navigate("certificates") })
        }
        composable("game_detail/{gameId}", arguments = listOf(navArgument("gameId") { type = NavType.IntType })) {
            val gameId = it.arguments?.getInt("gameId") ?: 0
            GameDetailScreen(
                viewModel = viewModel,
                gameId = gameId,
                onHints = { nav.navigate("hints/$gameId") },
                onHintRequest = { nav.navigate("hint_request/$gameId") },
                onClaim = { nav.navigate("claim/$gameId") },
                onAudience = { nav.navigate("audience_status/$gameId") },
            )
        }
        composable("hints/{gameId}", arguments = listOf(navArgument("gameId") { type = NavType.IntType })) {
            HintListScreen(viewModel, it.arguments?.getInt("gameId") ?: 0)
        }
        composable("hint_request/{gameId}", arguments = listOf(navArgument("gameId") { type = NavType.IntType })) {
            HintRequestScreen(viewModel, it.arguments?.getInt("gameId") ?: 0) { nav.popBackStack() }
        }
        composable("claim/{gameId}", arguments = listOf(navArgument("gameId") { type = NavType.IntType })) {
            ClaimScreen(viewModel, it.arguments?.getInt("gameId") ?: 0) { nav.popBackStack() }
        }
        composable("audience_status/{gameId}", arguments = listOf(navArgument("gameId") { type = NavType.IntType })) {
            val gameId = it.arguments?.getInt("gameId") ?: 0
            AudienceStatusScreen(viewModel, gameId) { nav.navigate("audience_events/$gameId") }
        }
        composable("audience_events/{gameId}", arguments = listOf(navArgument("gameId") { type = NavType.IntType })) {
            AudienceEventsScreen(viewModel, it.arguments?.getInt("gameId") ?: 0)
        }
        composable("certificates") {
            CertificateListScreen(viewModel) { nav.navigate("certificate_detail/$it") }
        }
        composable("certificate_detail/{certificateId}", arguments = listOf(navArgument("certificateId") { type = NavType.IntType })) {
            CertificateDetailScreen(viewModel, it.arguments?.getInt("certificateId") ?: 0)
        }
    }
}

@Composable
fun Status(viewModel: TreasureViewModel) {
    if (viewModel.loading) Text("요청을 처리하는 중입니다...", color = TreasureMuted, modifier = Modifier.padding(vertical = 8.dp))
    viewModel.error?.let { Text(it, color = MaterialTheme.colorScheme.error, modifier = Modifier.padding(vertical = 8.dp)) }
    viewModel.message?.let { Text(it, color = TreasurePrimaryDark, modifier = Modifier.padding(vertical = 8.dp)) }
}

@Composable
fun LoginScreen(viewModel: TreasureViewModel, onDone: () -> Unit) {
    var username by mutableStateOf("")
    var password by mutableStateOf("")
    LazyColumn(
        modifier = Modifier
            .fillMaxSize()
            .background(TreasureBackground)
            .systemBarsPadding()
            .imePadding(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        item {
            TreasureCard {
                Text("🧭 theTreasure", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                Text("Host는 퀘스트를 운영하고, Explorer는 보물을 찾고, Audience는 진행 상황을 관람합니다.", color = TreasureMuted)
                Spacer(Modifier.height(8.dp))
                OutlinedTextField(username, { username = it }, label = { Text("username") }, modifier = Modifier.fillMaxWidth())
                OutlinedTextField(password, { password = it }, label = { Text("password") }, visualTransformation = PasswordVisualTransformation(), modifier = Modifier.fillMaxWidth())
                PrimaryButton("Login", onClick = { viewModel.login(username, password, onDone) }, enabled = !viewModel.loading)
                Status(viewModel)
            }
        }
    }
}

@Composable
fun GameBoardScreen(viewModel: TreasureViewModel, onGame: (Int) -> Unit, onCertificates: () -> Unit) {
    LaunchedEffect(Unit) { viewModel.loadGames() }
    Screen("Quest Board") {
        SectionHeader("공표된 퀘스트", "참가하거나 관전할 수 있는 보물찾기 퀘스트입니다.")
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            SecondaryButton("Refresh", onClick = { viewModel.loadGames() }, modifier = Modifier.weight(1f))
            SecondaryButton("Certificates", onClick = onCertificates, modifier = Modifier.weight(1f))
        }
        if (viewModel.games.isEmpty() && !viewModel.loading) {
            EmptyState("표시할 퀘스트가 없습니다.", "Host가 퀘스트를 공표하면 이곳에 표시됩니다.")
        }
        viewModel.games.forEach { game ->
            TreasureCard(onClick = { onGame(game.id) }) {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                    Text(game.title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
                    StatusBadge(game.status)
                }
                Text(game.description, color = TreasureMuted, maxLines = 2, overflow = TextOverflow.Ellipsis)
                InfoRow("Treasure", game.treasureTitle)
                InfoRow("Host", game.hostNickname)
                InfoRow("Participants", "${game.approvedCount}/${game.maxExplorers}")
                InfoRow("Participation", game.participationType)
                Text(if (game.audienceEnabled) "Audience enabled" else "Audience disabled", color = TreasureMuted)
                PrimaryButton("상세 보기", onClick = { onGame(game.id) })
            }
        }
        Status(viewModel)
    }
}

@Composable
fun GameDetailScreen(
    viewModel: TreasureViewModel,
    gameId: Int,
    onHints: () -> Unit,
    onHintRequest: () -> Unit,
    onClaim: () -> Unit,
    onAudience: () -> Unit,
) {
    LaunchedEffect(gameId) { viewModel.loadGame(gameId) }
    val game = viewModel.selectedGame
    Screen("Quest Detail") {
        game?.let {
            TreasureCard {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                    Text(it.title, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
                    StatusBadge(it.status)
                }
                Text(it.description, color = TreasureMuted)
                InfoRow("Host", it.hostNickname)
                InfoRow("Participants", "${it.approvedCount}/${it.maxExplorers}")
                InfoRow("First hint", if (it.firstHintPublished) "Published" else "Not yet")
            }
            SectionHeader("Treasure summary")
            TreasureCard {
                Text(it.treasureTitle, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                InfoRow("Participation type", it.participationType)
                InfoRow("Audience", if (it.audienceEnabled) "Enabled" else "Disabled")
            }
            SectionHeader("My participation")
            TreasureCard {
                StatusBadge(it.myParticipationStatus ?: "None")
                it.myCertificate?.let { cert ->
                    Text("Certificate: ${cert.certificateCode}", fontWeight = FontWeight.Bold)
                    StatusBadge(cert.status)
                }
            }
            SectionHeader("Actions")
            if (it.myParticipationStatus == null) PrimaryButton("참가하기", onClick = { viewModel.join(gameId) })
            if (it.myParticipationStatus == "REQUESTED") EmptyState("승인 대기 중", "Host가 참가 신청을 승인하면 힌트와 발견 신고 기능을 사용할 수 있습니다.")
            if (it.myParticipationStatus == "APPROVED") {
                PrimaryButton("힌트 보기", onClick = onHints)
                SecondaryButton("추가 힌트 요청", onClick = onHintRequest)
                SecondaryButton("발견 신고", onClick = onClaim)
            }
            if (it.audienceEnabled) SecondaryButton("관전하기", onClick = onAudience)
        }
        Status(viewModel)
    }
}

@Composable
fun HintListScreen(viewModel: TreasureViewModel, gameId: Int) {
    LaunchedEffect(gameId) { viewModel.loadHints(gameId) }
    val personalHints = viewModel.hints.filter { it.isPersonal }
    val commonHints = viewModel.hints.filter { !it.isPersonal }
    Screen("Hints") {
        SecondaryButton("새로고침", onClick = { viewModel.loadHints(gameId) })
        if (personalHints.isNotEmpty()) {
            SectionHeader("개인 추가 힌트", "Host가 나에게만 제공한 추가 힌트입니다.")
            personalHints.forEach { hint -> HintCard(hint) }
        }
        viewModel.jigsawBoard?.let { board ->
            if (board.pieces.isNotEmpty() && board.gridSize != null) {
                JigsawBoard(board)
            }
        }
        viewModel.jigsawBoardError?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        SectionHeader("공개 힌트 목록")
        if (viewModel.hints.isEmpty() && !viewModel.loading) {
            EmptyState("공개된 힌트가 없습니다.", "퀘스트 시작 후 첫 번째 힌트와 개인 힌트가 이곳에 표시됩니다.")
        }
        commonHints.forEach { hint -> HintCard(hint) }
        Status(viewModel)
    }
}

@Composable
fun HintCard(hint: Hint) {
    TreasureCard {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            Text(hint.title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
            when {
                hint.isPersonal -> StatusBadge("EXTRA_HINT")
                hint.isFirstHint -> StatusBadge("FIRST_HINT")
            }
        }
        if (hint.contentText.isNotBlank()) Text(hint.contentText)
        Text(if (hint.isPersonal) "Personal hint" else "Common hint", color = TreasureMuted)
        hint.imageUrl?.let { imageUrl ->
            NetworkImage(imageUrl, "${hint.title} 힌트 이미지", Modifier.fillMaxWidth().height(180.dp))
        }
    }
}

@Composable
fun JigsawBoard(board: JigsawBoardResponse) {
    TreasureCard {
        SectionHeader("직소퍼즐 힌트판", "${board.unlockedCount} / ${board.totalPieces} 조각 공개")
        val gridSize = board.gridSize ?: return@TreasureCard
        board.pieces.chunked(gridSize).forEach { rowPieces ->
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                rowPieces.forEach { piece ->
                    JigsawCell(piece, Modifier.weight(1f))
                }
            }
            Spacer(Modifier.height(4.dp))
        }
    }
}

@Composable
fun JigsawCell(piece: JigsawBoardPiece, modifier: Modifier = Modifier) {
    val description = if (piece.isUnlocked) {
        "공개된 퍼즐 조각 ${piece.pieceIndex}, row ${piece.row}, col ${piece.col}"
    } else {
        "잠긴 퍼즐 조각 ${piece.pieceIndex}, row ${piece.row}, col ${piece.col}"
    }
    Box(
        modifier = modifier
            .aspectRatio(1f)
            .background(if (piece.isUnlocked) TreasureSurface else TreasureLocked)
            .border(1.dp, TreasureBorder)
            .semantics { contentDescription = description },
        contentAlignment = Alignment.Center,
    ) {
        if (piece.isUnlocked && piece.imageUrl != null) {
            NetworkImage(piece.imageUrl, description)
        } else {
            Text("🔒", style = MaterialTheme.typography.titleLarge, color = TreasureMuted)
        }
    }
}

@Composable
fun NetworkImage(url: String, description: String, modifier: Modifier = Modifier.fillMaxSize()) {
    var bitmap by remember(url) { mutableStateOf<android.graphics.Bitmap?>(null) }
    LaunchedEffect(url) {
        bitmap = withContext(Dispatchers.IO) {
            runCatching {
                java.net.URL(url).openStream().use { BitmapFactory.decodeStream(it) }
            }.getOrNull()
        }
    }
    bitmap?.let {
        Image(
            bitmap = it.asImageBitmap(),
            contentDescription = description,
            modifier = modifier,
            contentScale = ContentScale.Crop,
        )
    }
}

@Composable
fun HintRequestScreen(viewModel: TreasureViewModel, gameId: Int, onDone: () -> Unit) {
    var text by mutableStateOf("")
    Screen("Request Extra Hint") {
        SectionHeader("추가 힌트 요청", "Host에게 필요한 단서를 구체적으로 요청하세요.")
        TreasureCard {
            OutlinedTextField(text, { text = it }, label = { Text("request message") }, modifier = Modifier.fillMaxWidth())
            PrimaryButton("요청 제출", onClick = { viewModel.requestHint(gameId, text, onDone) }, enabled = text.isNotBlank() && !viewModel.loading)
        }
        Status(viewModel)
    }
}

@Composable
fun ClaimScreen(viewModel: TreasureViewModel, gameId: Int, onDone: () -> Unit) {
    var text by mutableStateOf("")
    var uri by mutableStateOf<Uri?>(null)
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) { uri = it }
    Screen("Submit Claim") {
        SectionHeader("발견 신고", "보물을 찾았다면 보물이 잘 보이도록 사진을 촬영해 업로드하세요. Host가 등록한 기준 사진과 자동 비교됩니다.")
        TreasureCard {
            OutlinedTextField(text, { text = it }, label = { Text("claim message (optional)") }, modifier = Modifier.fillMaxWidth())
            uri?.let { LocalUriImage(it, "선택한 발견 신고 인증 사진") }
            SecondaryButton(uri?.lastPathSegment ?: "인증 사진 선택", onClick = { picker.launch("image/*") })
            PrimaryButton(
                "발견 신고 제출",
                onClick = { uri?.let { viewModel.submitClaim(gameId, text, it, onDone) } },
                enabled = uri != null && !viewModel.loading,
            )
        }
        Status(viewModel)
    }
}

@Composable
fun LocalUriImage(uri: Uri, description: String) {
    val context = LocalContext.current
    var bitmap by remember(uri) { mutableStateOf<android.graphics.Bitmap?>(null) }
    LaunchedEffect(uri) {
        bitmap = withContext(Dispatchers.IO) {
            runCatching {
                context.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it) }
            }.getOrNull()
        }
    }
    bitmap?.let {
        Image(
            bitmap = it.asImageBitmap(),
            contentDescription = description,
            modifier = Modifier.fillMaxWidth().height(180.dp),
            contentScale = ContentScale.Crop,
        )
    }
}

@Composable
fun AudienceStatusScreen(viewModel: TreasureViewModel, gameId: Int, onEvents: () -> Unit) {
    LaunchedEffect(gameId) { viewModel.loadAudienceStatus(gameId) }
    Screen("Audience Status") {
        viewModel.audienceStatus?.let {
            TreasureCard {
                Text(it.title, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                StatusBadge(it.status)
                InfoRow("Participants", "${it.approvedCount}/${it.maxExplorers}")
                InfoRow("First hint", it.firstHintPublished.toString())
                InfoRow("Claim count", it.claimSubmittedCount.toString())
                InfoRow("Certificate issued", it.certificateIssued.toString())
                InfoRow("Completed", it.completedAt ?: "-")
                PrimaryButton("이벤트 로그 보기", onClick = onEvents)
            }
        } ?: EmptyState("Audience 상태를 불러오는 중입니다.", "퀘스트 진행 상태가 이곳에 표시됩니다.")
        Status(viewModel)
    }
}

@Composable
fun AudienceEventsScreen(viewModel: TreasureViewModel, gameId: Int) {
    LaunchedEffect(gameId) { viewModel.loadAudienceEvents(gameId) }
    Screen("Audience Events") {
        if (viewModel.audienceEvents.isEmpty() && !viewModel.loading) {
            EmptyState("이벤트 로그가 없습니다.", "퀘스트가 진행되면 공표, 힌트, 신고, 인증서 이벤트가 표시됩니다.")
        }
        viewModel.audienceEvents.forEach {
            TreasureCard {
                StatusBadge(it.eventType)
                Text(it.message)
                Text(it.createdAt, color = TreasureMuted)
            }
        }
        Status(viewModel)
    }
}

@Composable
fun CertificateListScreen(viewModel: TreasureViewModel, onDetail: (Int) -> Unit) {
    LaunchedEffect(Unit) { viewModel.loadCertificates() }
    Screen("My Certificates") {
        if (viewModel.certificates.isEmpty() && !viewModel.loading) {
            EmptyState("보유한 인증서가 없습니다.", "발견 신고가 승인되면 인증서가 이곳에 표시됩니다.")
        }
        viewModel.certificates.forEach {
            TreasureCard(onClick = { onDetail(it.id) }) {
                Text(it.treasureTitle, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                Text(it.gameTitle, color = TreasureMuted)
                Text(it.certificateCode, fontWeight = FontWeight.Bold)
                StatusBadge(it.status)
                InfoRow("Issued", it.issuedAt)
                InfoRow("Expires", it.expiresAt)
            }
        }
        Status(viewModel)
    }
}

@Composable
fun CertificateDetailScreen(viewModel: TreasureViewModel, certificateId: Int) {
    LaunchedEffect(Unit) { if (viewModel.certificates.isEmpty()) viewModel.loadCertificates() }
    val certificate = viewModel.certificates.firstOrNull { it.id == certificateId }
    Screen("Certificate Detail") {
        certificate?.let {
            TreasureCard {
                Text(it.certificateCode, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                StatusBadge(it.status)
                InfoRow("Treasure", it.treasureTitle)
                InfoRow("Quest", it.gameTitle)
                InfoRow("Issued", it.issuedAt)
                InfoRow("Expires", it.expiresAt)
            }
        } ?: EmptyState("인증서를 찾을 수 없습니다.", "목록에서 인증서를 다시 선택하세요.")
        Status(viewModel)
    }
}

@Composable
fun Screen(title: String, content: @Composable ColumnScope.() -> Unit) {
    LazyColumn(
        modifier = Modifier
            .fillMaxSize()
            .background(TreasureBackground)
            .systemBarsPadding()
            .imePadding(),
        contentPadding = PaddingValues(start = 16.dp, top = 16.dp, end = 16.dp, bottom = 32.dp),
    ) {
        item {
            Text(title, style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
            Spacer(Modifier.height(12.dp))
        }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp), content = content)
        }
    }
}
